param([string]$Log = 'C:\a5\logs\configure-main.log')
$ErrorActionPreference = 'Continue'
$env:PATH = "C:\tools\winlibs\mingw64\bin;C:\Program Files\Git\cmd;C:\Program Files\Git\usr\bin;$env:PATH"
$env:SSL_CERT_FILE = "C:\Program Files\Git\ucrt64\etc\ssl\certs\ca-bundle.crt"
New-Item -ItemType Directory -Force C:\a5\logs | Out-Null
Set-Location C:\a5\anyps5
"branch=$(git branch --show-current) head=$(git rev-parse --short=11 HEAD)"
$py = (py -3 -c "import sys; print(sys.executable)").Trim() -replace "\\", "/"
"python=$py"
$t = Get-Date
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc -DCMAKE_CXX_COMPILER=g++ -DBUILD_TESTING=ON "-DPython3_EXECUTABLE=$py" *> $Log
"configure exit=$LASTEXITCODE elapsed=$((Get-Date) - $t)"
Get-Content $Log -Tail 15
