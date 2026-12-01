param([string]$Test, [int]$N = 20)
$env:PATH = "C:\tools\winlibs\mingw64\bin;C:\Program Files\Git\cmd;C:\Program Files\Git\usr\bin;$env:PATH"
$env:ANYPS5_REQUIRE_VULKAN='1'; $env:ANYPS5_NO_SHADER_CACHE='1'; $env:VK_LOADER_DEBUG='layer'
Set-Location C:\a5\anyps5
foreach ($val in $true, $false) {
  if ($val) { $env:VK_INSTANCE_LAYERS='VK_LAYER_KHRONOS_validation' } else { Remove-Item Env:VK_INSTANCE_LAYERS -ErrorAction SilentlyContinue }
  $pass = 0; $fail = 0; $msgs = @()
  for ($i = 1; $i -le $N; $i++) {
    $o = ctest --test-dir build -R "^$Test$" -V 2>&1 | Out-String
    if ($LASTEXITCODE -eq 0) { $pass++ } else { $fail++; $msgs += (($o -split "`n") | Where-Object { $_ -match 'AGC graphics:|took|instead' } | Select-Object -First 1) }
  }
  "validation=$val runs=$N pass=$pass fail=$fail"
  $msgs | Sort-Object -Unique | ForEach-Object { "  $_".TrimEnd() }
}
