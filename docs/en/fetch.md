# Experimental Fastfetch integration

`nmlb fetch` is an optional preview of the new interface. The existing check,
scan, manual and assess commands are unchanged.

Install Fastfetch from a trusted distribution package (Fedora:
`sudo dnf install fastfetch`). On the experimental branch, install NMLB as
usual and run `nmlb --lang en fetch`. Use `--no-color` for plain ASCII.
Wide terminals show the logo beside the hardware and assessment; narrow
terminals stack them. No persistent report is saved.

The C hardware engine is the upstream Fastfetch executable, not a vendored
fork. Its JSON fields were inspected at [2.72.0](https://github.com/fastfetch-cli/fastfetch/tree/2.72.0).
The optional integration runs a fixed module configuration, not the user's
Fastfetch configuration. It accepts only selected output fields, does not
display raw JSON, IP addresses, serial numbers or mount paths, uses a bounded
subprocess, and is disabled when running as root. The upstream process may
read additional metadata internally. No SMART or benchmark module is enabled.

The native Python collector and existing assessment rules remain authoritative.
The additional observations are display-only and are not written to machine or
assessment reports. Physical RAM or board information may be unavailable
without privileges; no privilege escalation is attempted. Missing Fastfetch,
unsupported versions or errors fall back to the native view.

Fastfetch is a separate MIT-licensed project:
https://github.com/fastfetch-cli/fastfetch/blob/2.72.0/LICENSE.
No upstream C source is copied in this preview. A future native extension or
vendored fork needs its own licensing, dependency and portability review.

The system overview now includes optional uptime, package counts, display, desktop, window manager, shell and terminal information. It uses local session context when available, while keeping the explicit config and temporary cache. The logo is an ASCII conversion of the project's original artwork. Assessment output remains separate.

The default interactive command is now `nmlb`: overview, 14 workload screens, Linux options and then the action menu. The workload budgets are local heuristic starting points, not benchmarks or verified application requirements. The experimental `fetch` alias prints the overview without a menu. The menu saves the displayed native snapshot, not the supplementary Fastfetch data. The configured shell is shown without claiming a detected version.
