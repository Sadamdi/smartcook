"""Run a shell script file on the VPS: python sc_ssh.py <script-file> [timeout].
Prints stdout/stderr, then __EXIT_STATUS__=<code>."""
import sys

from _conn import connect


def main():
    if len(sys.argv) < 2:
        print("usage: sc_ssh.py <script-file> [timeout-seconds]")
        return 2
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        script = fh.read()
    timeout = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    cli = connect()
    try:
        stdin, stdout, stderr = cli.exec_command("bash -s", timeout=timeout)
        stdin.write(script)
        stdin.channel.shutdown_write()
        out = stdout.read()
        err = stderr.read()
        code = stdout.channel.recv_exit_status()
    finally:
        cli.close()
    sys.stdout.buffer.write(out)
    sys.stdout.buffer.write(err)
    sys.stdout.write(f"\n__EXIT_STATUS__={code}\n")
    return 0 if code == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
