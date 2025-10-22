import time
from typing import Dict, Tuple


class ProcessUtil:
	_io_snapshots: Dict[int, Tuple[float, int]] = {}

	@staticmethod
	def writing_disk(pid, min_bytes=1):
		"""Return True if the process increased disk writes since previous call.

		Designed for polling loops that control their own sleep intervals. The first
		invocation for a PID returns False while establishing the baseline counters.
		"""
		try:  # Lazy import to avoid hard dependency during module load
			import psutil  # type: ignore
		except ImportError as exc:  # pragma: no cover - defensive fallback
			raise RuntimeError(
				"psutil is required to inspect process I/O activity"
			) from exc

		try:
			process = psutil.Process(pid)
		except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
			ProcessUtil._io_snapshots.pop(pid, None)
			return False

		if not process.is_running():
			ProcessUtil._io_snapshots.pop(pid, None)
			return False

		try:
			before = process.io_counters()
		except (psutil.Error, AttributeError):
			ProcessUtil._io_snapshots.pop(pid, None)
			return False

		if before is None:
			ProcessUtil._io_snapshots.pop(pid, None)
			return False

		now = time.monotonic()
		previous = ProcessUtil._io_snapshots.get(pid)
		ProcessUtil._io_snapshots[pid] = (now, before.write_bytes)

		if previous is None:
			return False

		_, prev_bytes = previous
		delta = before.write_bytes - prev_bytes
		if delta < 0:
			# Counters reset; update snapshot and report no activity.
			ProcessUtil._io_snapshots[pid] = (now, before.write_bytes)
			return False

		return delta >= max(min_bytes, 0)