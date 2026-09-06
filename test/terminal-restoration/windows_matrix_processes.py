"""Process selection for the isolated Windows GUI test instance."""
import ntpath


def select_desktops(processes, app, profile):
    # Legacy image-name selection, retained here to reproduce the scope bug.
    names = {"code.exe", "code - oss.exe", "code - insiders.exe", "ssh.exe"}
    return [p for p in processes
            if ntpath.basename(p.get("ExecutablePath") or "").lower() in names]
