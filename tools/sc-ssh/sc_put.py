"""Upload a file atomically: python sc_put.py <local> <remote-path> [mode-decimal].
Streams the bytes through `cat` into <remote>.part, checks the size, then
renames, so readers never see half a file. (SFTP is not usable on this VPS.)"""
import os
import shlex
import sys

from _conn import connect

CHUNK = 256 * 1024


def main():
    if len(sys.argv) < 3:
        print("usage: sc_put.py <local> <remote> [mode]")
        return 2
    local, remote = sys.argv[1], sys.argv[2]
    if not remote.startswith("/"):
        # Git Bash rewrites "/root/x" into "C:/Program Files/Git/root/x".
        print(f"remote path must be absolute, got {remote!r} "
              "(from Git Bash set MSYS_NO_PATHCONV=1)")
        return 2
    mode = int(sys.argv[3]) if len(sys.argv) > 3 else 0o644
    size = os.path.getsize(local)
    part = shlex.quote(remote + ".part")
    dst = shlex.quote(remote)
    cmd = (f"cat > {part} && test $(stat -c %s {part}) -eq {size} "
           f"&& chmod {mode:o} {part} && mv -f {part} {dst}")
    cli = connect()
    try:
        stdin, stdout, stderr = cli.exec_command(cmd)
        with open(local, "rb") as fh:
            while True:
                buf = fh.read(CHUNK)
                if not buf:
                    break
                stdin.write(buf)
        stdin.channel.shutdown_write()
        code = stdout.channel.recv_exit_status()
        err = stderr.read().decode("utf-8", "replace").strip()
    finally:
        cli.close()
    if code != 0:
        print(f"upload failed ({code}): {err}")
        return 1
    print(f"uploaded {local} -> {remote} ({size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
