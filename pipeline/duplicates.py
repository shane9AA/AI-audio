"""Module 7: Exact SHA-256 matching, audio fingerprinting, and acoustic similarity detection.

Runs 100% locally. Identifies duplicates/near-duplicates inside the dataset only and
never claims to prove training-data originality or authorship.
"""

from __future__ import annotations

import hashlib
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import librosa
import numpy as np

from .config import DuplicatesConfig
from .ffmpeg_utils import find_fpcalc
from .models import AudioMetadata, DuplicateMatch, DuplicateReport


class _UnionFind:
    def __init__(self, items: list[str]) -> None:
        self.parent = {x: x for x in items}

    def find(self, x: str) -> str:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if ra < rb:
                self.parent[rb] = ra
            else:
                self.parent[ra] = rb

    def groups(self) -> list[list[str]]:
        buckets: dict[str, list[str]] = defaultdict(list)
        for item in sorted(self.parent.keys()):
            buckets[self.find(item)].append(item)
        return [g for g in buckets.values() if len(g) > 1]


def compute_audio_fingerprint(audio_path: str | Path, cfg: DuplicatesConfig) -> tuple[dict[str, list[int]], np.ndarray, float]:
    """Compute a local spectral-peak constellation fingerprint (hash -> frame offsets) and MFCC embedding.

    Storing frame timestamps per hash enables time-offset consistency voting so long,
    distinct recordings in the same acoustic domain do not falsely match via hash saturation.
    Returns (fingerprint_index, normalized_embedding, duration_sec).
    """
    y, sr = librosa.load(str(audio_path), sr=cfg.sample_rate_hz, mono=True)
    duration_sec = float(y.size / sr) if sr > 0 else 0.0
    if y.size < cfg.fingerprint_n_fft:
        # Pad short audio cleanly so STFT still produces a valid fingerprint
        y = np.pad(y, (0, max(0, cfg.fingerprint_n_fft - y.size)))

    peak_amp = float(np.max(np.abs(y)))
    if peak_amp > 0:
        y = y / peak_amp

    # Spectral-peak constellation hashes
    stft_mag = np.abs(
        librosa.stft(y, n_fft=cfg.fingerprint_n_fft, hop_length=cfg.fingerprint_hop_length)
    )
    log_mag = np.log1p(stft_mag)
    # Limit frequency bins to speech-relevant band (up to 4 kHz) for robustness
    freqs = librosa.fft_frequencies(sr=sr, n_fft=cfg.fingerprint_n_fft)
    max_bin = int(np.searchsorted(freqs, min(4000.0, sr / 2.0)))
    band = log_mag[: max(16, max_bin), :]

    peaks: list[tuple[int, int]] = []  # (time_frame, freq_bin)
    k = max(1, cfg.fingerprint_top_peaks_per_frame)
    for t in range(band.shape[1]):
        col = band[:, t]
        if float(np.max(col)) < 0.05:
            continue
        top_idx = np.argpartition(col, -min(k, col.size))[-min(k, col.size) :]
        for f_bin in sorted(int(i) for i in top_idx):
            peaks.append((t, f_bin))

    fp_index: dict[str, list[int]] = defaultdict(list)
    fan = max(1, cfg.fingerprint_fan_value)
    for i, (t1, f1) in enumerate(peaks):
        paired = 0
        for j in range(i + 1, len(peaks)):
            t2, f2 = peaks[j]
            dt = t2 - t1
            if dt <= 0:
                continue
            if dt > 25:
                break
            token = f"{f1}:{f2}:{dt}"
            digest = hashlib.blake2b(token.encode("ascii"), digest_size=6).hexdigest()
            if len(fp_index[digest]) < 8:
                fp_index[digest].append(t1)
            paired += 1
            if paired >= fan:
                break

    # Compact MFCC mean+std embedding for acoustic similarity
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20, n_fft=cfg.fingerprint_n_fft, hop_length=cfg.fingerprint_hop_length)
    emb = np.concatenate([np.mean(mfcc, axis=1), np.std(mfcc, axis=1)]).astype(np.float32)
    norm = float(np.linalg.norm(emb))
    if norm > 0:
        emb = emb / norm

    return dict(fp_index), emb, duration_sec


def aligned_fingerprint_score(a: dict[str, list[int]], b: dict[str, list[int]]) -> float:
    """Compute time-offset-consistent constellation hash match ratio.

    Counts matching hash occurrences grouped by quantized offset bin (dt = t_b - t_a)
    and normalizes the strongest offset peak by the smaller recording's total anchor count.
    """
    if not a or not b:
        return 0.0
    common = a.keys() & b.keys()
    if not common:
        return 0.0
    offset_votes: dict[int, int] = defaultdict(int)
    for h in common:
        times_a = a[h]
        times_b = b[h]
        # Skip extremely frequent hashes that carry low discriminative value
        if len(times_a) > 6 or len(times_b) > 6:
            continue
        for ta in times_a:
            for tb in times_b:
                bucket = (tb - ta) // 2
                offset_votes[bucket] += 1
    if not offset_votes:
        return 0.0
    # Sum best bucket plus immediate neighbors to allow minor codec/jitter drift
    best_bucket = max(offset_votes, key=offset_votes.get)
    best_votes = sum(offset_votes.get(best_bucket + d, 0) for d in (-1, 0, 1))
    denom = min(
        sum(min(len(v), 6) for v in a.values() if len(v) <= 6),
        sum(min(len(v), 6) for v in b.values() if len(v) <= 6),
    )
    if denom <= 0:
        return 0.0
    return float(min(1.0, best_votes / denom))


def jaccard_similarity(a: set[str] | dict[str, list[int]], b: set[str] | dict[str, list[int]]) -> float:
    if not a or not b:
        return 0.0
    keys_a = set(a.keys()) if isinstance(a, dict) else a
    keys_b = set(b.keys()) if isinstance(b, dict) else b
    union = len(keys_a | keys_b)
    return float(len(keys_a & keys_b) / union) if union > 0 else 0.0


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0.0:
        return 0.0
    return float(np.dot(a, b) / denom)


def detect_duplicates(
    records: list[AudioMetadata],
    cfg: DuplicatesConfig,
    audio_path_overrides: dict[str, str] | None = None,
) -> DuplicateReport:
    """Run exact SHA-256 matching, audio fingerprinting, and similarity checks."""
    if not cfg.enabled:
        return DuplicateReport(status="skipped_disabled", total_files_analyzed=0)

    fpcalc_available = find_fpcalc() is not None
    report = DuplicateReport(
        status="completed",
        total_files_analyzed=len(records),
        fpcalc_available=fpcalc_available,
    )

    if len(records) < 2:
        return report

    file_ids = [r.file_id for r in records]
    exact_uf = _UnionFind(file_ids)
    near_uf = _UnionFind(file_ids)
    exact_pairs: set[tuple[str, str]] = set()

    # 1. Exact SHA-256 matching
    if cfg.exact_sha256:
        by_hash: dict[str, list[AudioMetadata]] = defaultdict(list)
        for rec in records:
            if rec.sha256:
                by_hash[rec.sha256].append(rec)
        for sha_hex, group in by_hash.items():
            if len(group) > 1:
                for rec_a, rec_b in combinations(sorted(group, key=lambda r: r.file_id), 2):
                    exact_uf.union(rec_a.file_id, rec_b.file_id)
                    pair = (rec_a.file_id, rec_b.file_id)
                    exact_pairs.add(pair)
                    report.matches.append(
                        DuplicateMatch(
                            file_id_a=rec_a.file_id,
                            file_id_b=rec_b.file_id,
                            duplicate_type="exact_sha256",
                            similarity_score=1.0,
                            duration_diff_sec=0.0,
                            details=f"Identical SHA-256: {sha_hex[:16]}...",
                        )
                    )

    # 2. Acoustic fingerprinting & embedding similarity
    if cfg.audio_fingerprint or cfg.similarity_check:
        features: dict[str, tuple[set[str], np.ndarray, float]] = {}
        for rec in records:
            path_to_use = (audio_path_overrides or {}).get(rec.file_id, rec.preserved_path)
            if not Path(path_to_use).exists():
                report.errors.append({"file_id": rec.file_id, "error": f"Audio file not found: {path_to_use}"})
                continue
            try:
                features[rec.file_id] = compute_audio_fingerprint(path_to_use, cfg)
            except Exception as exc:
                report.errors.append({"file_id": rec.file_id, "error": f"Fingerprinting failed: {exc}"})

        for rec_a, rec_b in combinations(sorted(records, key=lambda r: r.file_id), 2):
            pair = (rec_a.file_id, rec_b.file_id)
            if pair in exact_pairs:
                continue
            feat_a = features.get(rec_a.file_id)
            feat_b = features.get(rec_b.file_id)
            if feat_a is None or feat_b is None:
                continue

            fp_a, emb_a, dur_a = feat_a
            fp_b, emb_b, dur_b = feat_b
            dur_diff = abs(dur_a - dur_b)
            max_dur = max(dur_a, dur_b, 1e-6)
            if dur_diff / max_dur > cfg.min_duration_diff_ratio:
                continue

            aligned_fp = aligned_fingerprint_score(fp_a, fp_b) if cfg.audio_fingerprint else 0.0
            jacc = jaccard_similarity(fp_a, fp_b) if cfg.audio_fingerprint else 0.0
            cos = cosine_similarity(emb_a, emb_b) if cfg.similarity_check else 0.0

            is_fp_match = cfg.audio_fingerprint and aligned_fp >= cfg.fingerprint_jaccard_threshold
            # Global MFCC mean/std cosine alone can exceed 0.95 for two distinct recordings
            # from the same room/speaker group; require temporal alignment support when fingerprinting is on.
            is_sim_match = (
                cfg.similarity_check
                and cos >= cfg.embedding_cosine_threshold
                and (not cfg.audio_fingerprint or aligned_fp >= 0.05)
            )

            if is_fp_match or is_sim_match:
                near_uf.union(rec_a.file_id, rec_b.file_id)
                dup_type = "near_fingerprint" if is_fp_match else "near_similarity"
                score = aligned_fp if is_fp_match else cos
                report.matches.append(
                    DuplicateMatch(
                        file_id_a=rec_a.file_id,
                        file_id_b=rec_b.file_id,
                        duplicate_type=dup_type,
                        similarity_score=round(score, 4),
                        fingerprint_jaccard=round(jacc, 4) if cfg.audio_fingerprint else None,
                        embedding_cosine=round(cos, 4) if cfg.similarity_check else None,
                        duration_diff_sec=round(dur_diff, 3),
                        details=(
                            f"aligned_fp={aligned_fp:.3f}, fp_jaccard={jacc:.3f}, "
                            f"emb_cosine={cos:.3f}, dur_diff={dur_diff:.2f}s"
                        ),
                    )
                )

    report.exact_groups = exact_uf.groups()
    report.near_duplicate_groups = near_uf.groups()
    return report
