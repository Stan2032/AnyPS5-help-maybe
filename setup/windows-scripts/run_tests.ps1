param(
  [Parameter(Mandatory)][string]$Label,
  [Parameter(Mandatory)][string]$Regex,
  [switch]$Validation,
  [int]$Jobs = 6
)
$ErrorActionPreference = 'Continue'
$env:PATH = "C:\tools\winlibs\mingw64\bin;C:\Program Files\Git\cmd;C:\Program Files\Git\usr\bin;$env:PATH"
$env:ANYPS5_REQUIRE_VULKAN = '1'
$env:ANYPS5_NO_SHADER_CACHE = '1'
$env:VK_LOADER_DEBUG = 'layer'
if ($Validation) { $env:VK_INSTANCE_LAYERS = 'VK_LAYER_KHRONOS_validation' } else { Remove-Item Env:VK_INSTANCE_LAYERS -ErrorAction SilentlyContinue }
Remove-Item Env:VK_LAYER_PATH, Env:VK_ADD_LAYER_PATH -ErrorAction SilentlyContinue
Set-Location C:\a5\anyps5
$dir = "C:\a5\logs\$Label"
New-Item -ItemType Directory -Force $dir | Out-Null
$meta = @(
  "label=$Label",
  "regex=$Regex",
  "validation=$([bool]$Validation)",
  "jobs=$Jobs",
  "head=$(git rev-parse HEAD)",
  "describe=$(git log -1 --format='%h %s')",
  "start=$(Get-Date -Format o)",
  "env ANYPS5_REQUIRE_VULKAN=$env:ANYPS5_REQUIRE_VULKAN ANYPS5_NO_SHADER_CACHE=$env:ANYPS5_NO_SHADER_CACHE VK_INSTANCE_LAYERS=$env:VK_INSTANCE_LAYERS VK_LOADER_DEBUG=$env:VK_LOADER_DEBUG"
)
$meta | Out-File -Encoding utf8 "$dir\meta.txt"
Remove-Item build\Testing\Temporary\LastTestsFailed.log -ErrorAction SilentlyContinue
$t = Get-Date
ctest --test-dir build -R $Regex -V -j $Jobs --output-junit "$dir\junit.xml" --test-output-size-passed 4000000 --test-output-size-failed 4000000 *> "$dir\ctest.log"
$rc = $LASTEXITCODE
"sweep_exit=$rc sweep_elapsed=$((Get-Date) - $t)" | Tee-Object -FilePath "$dir\meta.txt" -Append

$failed = @()
if (Test-Path build\Testing\Temporary\LastTestsFailed.log) {
  $failed = Get-Content build\Testing\Temporary\LastTestsFailed.log | ForEach-Object { ($_ -split ':', 2)[1] }
}
"failed_count=$($failed.Count)" | Tee-Object -FilePath "$dir\meta.txt" -Append
$i = 0
foreach ($name in $failed) {
  $i++
  $rx = '^' + [regex]::Escape($name) + '$'
  ctest --test-dir build -R $rx -V --output-junit "$dir\solo-$i.xml" --test-output-size-passed 4000000 --test-output-size-failed 4000000 *> "$dir\solo-$i.log"
  "solo $i $name exit=$LASTEXITCODE" | Tee-Object -FilePath "$dir\meta.txt" -Append
}
"RUN_DONE label=$Label total_elapsed=$((Get-Date) - $t)" | Tee-Object -FilePath "$dir\meta.txt" -Append
