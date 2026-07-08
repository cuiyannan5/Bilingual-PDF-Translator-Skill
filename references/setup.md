# Setup on Windows and macOS

## Requirements

- Python 3.10-3.12. Prefer Python 3.11 when choosing a new runtime.
- Internet access for dependency installation and DeepSeek API calls.
- A DeepSeek API key with available quota.

Do not put an API key in source code, a PDF, a command argument, or a committed `.env` file.

## Windows PowerShell

From the skill directory:

```powershell
py -3.11 .\scripts\bootstrap.py --install --venv .\.venv
$secureKey = Read-Host "DeepSeek API key" -AsSecureString
$keyPtr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureKey)
try { $env:DEEPSEEK_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($keyPtr) }
finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($keyPtr); Remove-Variable secureKey,keyPtr }
.\.venv\Scripts\python.exe .\scripts\bootstrap.py --check --venv .\.venv
```

`$env:...` configures only the current PowerShell session. If the user explicitly wants a persistent user-level variable, ask permission, read the key without echoing it, then use:

```powershell
$secureKey = Read-Host "DeepSeek API key" -AsSecureString
$keyPtr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureKey)
try {
  $plainKey = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($keyPtr)
  [Environment]::SetEnvironmentVariable("DEEPSEEK_API_KEY", $plainKey, "User")
} finally {
  [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($keyPtr)
  Remove-Variable secureKey,keyPtr,plainKey -ErrorAction SilentlyContinue
}
```

Open a new terminal before relying on the persistent value.

## macOS (zsh)

From the skill directory:

```bash
python3.11 scripts/bootstrap.py --install --venv .venv
read -s "DEEPSEEK_API_KEY?DeepSeek API key: "; export DEEPSEEK_API_KEY; echo
.venv/bin/python scripts/bootstrap.py --check --venv .venv
```

The `export` applies only to the current shell. For persistent configuration, ask permission before editing `~/.zshrc`. Prefer a secret manager or a manually added line; warn that shell profile files store the value as plaintext:

```bash
export DEEPSEEK_API_KEY='replace-with-key'
```

After editing, open a new terminal or run `source ~/.zshrc`.

## Translate

Windows:

```powershell
.\.venv\Scripts\python.exe .\scripts\translate_pdf.py C:\path\paper.pdf --output C:\path\paper_en-zh.pdf
```

macOS:

```bash
.venv/bin/python scripts/translate_pdf.py /path/paper.pdf --output /path/paper_en-zh.pdf
```

Use paths outside the skill folder if desired; quote paths containing spaces.
