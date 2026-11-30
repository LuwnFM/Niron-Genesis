# Native Windows NAS host (U0)

The PE32+ host adapter reuses the x86-64 NiCE-Fusion U0 kernel, with Windows Kernel32 imports instead of Linux system calls. No C runtime, heap allocation, WSL or Linux VM. Supported host: Windows x86-64; target encoding remains the existing NAS x86-64/AArch64 subset. The five modes 0, 1, 2, 3 and a retain the same binary stdout, exit codes, grammar and 64 KiB / 256-label limits. Use cmd.exe binary redirection, not a text PowerShell pipeline. The executable accepts one ASCII mode argument, optionally quoted, and no additional arguments.

PE fixed base, RX code, RW imports, explicit stack reservation and guard probing; no ASLR relocation table or unwind info yet. The initial WinAPI boundary recognizes normal pipe EOF, retries short writes in the kernel, maps API errors to status 1, and rejects invalid input with 2 or capacity overflow with 3. Outputs are provisional until status 0.

The source generator changes only the host entry/I/O/exit boundary of U0. GNU as and Python are independent developer/audit tools; once a canonical PE image is available, Windows G0 materializes it without them. Windows-native differential CI compares status and bytes against the Linux U0 oracle. This host port does not yet include P0–P2, L0/L1 or Crystal; they require a separate seekable-file/platform adapter.
