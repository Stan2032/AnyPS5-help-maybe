param([string]$Log = 'C:\a5\logs\build-main.log', [int]$Jobs = 8)
$ErrorActionPreference = 'Continue'
$env:PATH = "C:\tools\winlibs\mingw64\bin;C:\Program Files\Git\cmd;C:\Program Files\Git\usr\bin;$env:PATH"
$env:SSL_CERT_FILE = "C:\Program Files\Git\ucrt64\etc\ssl\certs\ca-bundle.crt"
Set-Location C:\a5\anyps5
$t = Get-Date
"start $(Get-Date -Format o) head=$(git rev-parse --short=11 HEAD) jobs=$Jobs" | Out-File -Encoding utf8 $Log
cmake --build build --parallel $Jobs *>> $Log
$rc = $LASTEXITCODE
"BUILD_DONE exit=$rc elapsed=$((Get-Date) - $t)" | Tee-Object -FilePath $Log -Append
