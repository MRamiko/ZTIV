$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA 'ZTIV\llama-b13712'
New-Item -ItemType Directory -Path $root -Force | Out-Null
function Get-ZtivArtifact($Name, $Url, $Digest) {
    $file = Join-Path $root $Name
    if (!(Test-Path -LiteralPath $file)) {
        Write-Host "Downloading $Name"
        & curl.exe --fail --location --retry 2 --output "$file.part" $Url
        if ($LASTEXITCODE -ne 0) { throw "Download failed: $Name" }
        if ((Get-FileHash -LiteralPath "$file.part" -Algorithm SHA256).Hash -ne $Digest) { throw "Checksum mismatch: $Name" }
        Move-Item -LiteralPath "$file.part" -Destination $file
    } elseif ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $Digest) {
        throw "Existing file differs from expected checksum: $file"
    }
    return $file
}
$zip = Get-ZtivArtifact 'runtime.zip' 'https://github.com/ggml-org/llama.cpp/releases/download/b13712/llama-b13712-bin-win-cpu-x64.zip' '6581956c33d377e206cb29090cbc36266412b47c2e9a20f710739e7f1ab3957a'
$model = Get-ZtivArtifact 'qwen.gguf' 'https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf' '6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e'
$bin = Join-Path $root 'bin'
Expand-Archive -LiteralPath $zip -DestinationPath $bin -Force
$server = Get-ChildItem -LiteralPath $bin -Filter llama-server.exe -File -Recurse | Select-Object -First 1
if (!$server) { throw 'Server missing from archive' }
& $server.FullName -m $model --alias qwen-local --host 127.0.0.1 --port 8080 -t 4 -c 4096 -np 1
