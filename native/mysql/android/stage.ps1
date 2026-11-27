param(
    [Parameter(Mandatory)][ValidateSet('armeabi-v7a','arm64-v8a','x86_64')][string]$Abi,
    [Parameter(Mandatory)][string]$Runtime,
    [Parameter(Mandatory)][string]$ReadElf
)
$ErrorActionPreference = 'Stop'
$Runtime = (Resolve-Path -LiteralPath $Runtime).ProviderPath
$ReadElf = (Resolve-Path -LiteralPath $ReadElf).ProviderPath
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).ProviderPath
$required = @('bin/mysqld','bin/qfli_mysql_launcher','lib/libqfli_mysql_bridge.so',
    'lib/libc++_shared.so','share/english/errmsg.sys','share/charsets/Index.xml','share/icu/icudt77l/unames.icu',
    'licenses/mysql-LICENSE','licenses/openssl-LICENSE.txt','licenses/android-ndk-NOTICE','PROVENANCE.txt')
foreach ($name in $required) {
    if (-not (Test-Path -LiteralPath (Join-Path $Runtime $name) -PathType Leaf)) {
        throw "Incomplete Android Oracle runtime: $name"
    }
}
$nativeNames = @{
    'bin/mysqld' = 'libqfli_mysqld_exec.so'
    'bin/qfli_mysql_launcher' = 'libqfli_mysql_launcher_exec.so'
    'lib/libqfli_mysql_bridge.so' = 'libqfli_mysql_bridge.so'
    'lib/libc++_shared.so' = 'libc++_shared.so'
}
$out = Join-Path $repo 'native/build/mysql-android'
$native = Join-Path $out "jniLibs/$Abi"
$assets = Join-Path $out 'assets'
New-Item -ItemType Directory -Force -Path $native,$assets | Out-Null
$data = [Collections.Generic.List[IO.FileInfo]]::new()
$digests = [Collections.Generic.List[string]]::new()
$publicLibraries = @('libc.so','libm.so','libdl.so','liblog.so','libc++_shared.so')
foreach ($file in Get-ChildItem -LiteralPath $Runtime -Recurse -File | Sort-Object FullName) {
    $relative = [IO.Path]::GetRelativePath($Runtime,$file.FullName).Replace('\','/')
    $bytes = [IO.File]::ReadAllBytes($file.FullName)
    $isElf = $bytes.Length -ge 64 -and $bytes[0] -eq 127 -and $bytes[1] -eq 69 -and $bytes[2] -eq 76 -and $bytes[3] -eq 70
    if ($nativeNames.ContainsKey($relative) -and -not $isElf) { throw "Oracle native input is not ELF: $relative" }
    if ($isElf) {
        if (-not $nativeNames.ContainsKey($relative)) { throw "Unexpected Android Oracle native file: $relative" }
        $expected = switch ($Abi) {
            'armeabi-v7a' { 40 }
            'arm64-v8a' { 183 }
            'x86_64' { 62 }
        }
        $expectedInterpreter = if ($Abi -eq 'armeabi-v7a') { '/system/bin/linker' } else { '/system/bin/linker64' }
        if ($bytes[4] -ne $(if ($Abi -eq 'armeabi-v7a') { 1 } else { 2 }) -or $bytes[5] -ne 1 -or [BitConverter]::ToUInt16($bytes,18) -ne $expected -or [BitConverter]::ToUInt16($bytes,16) -ne 3) {
            throw "Oracle native input must be a matching Android PIE/shared object: $relative"
        }
        $is64 = $bytes[4] -eq 2
        if ($is64) {
            $table = [BitConverter]::ToUInt64($bytes,32)
            $size = [BitConverter]::ToUInt16($bytes,54)
            $count = [BitConverter]::ToUInt16($bytes,56)
            $offsetAt = 8
            $addressAt = 16
            $fileSizeAt = 32
            $alignmentAt = 48
        } else {
            $table = [BitConverter]::ToUInt32($bytes,28)
            $size = [BitConverter]::ToUInt16($bytes,42)
            $count = [BitConverter]::ToUInt16($bytes,44)
            $offsetAt = 4
            $addressAt = 8
            $fileSizeAt = 16
            $alignmentAt = 28
        }
        if ($count -eq 0 -or $size -lt $(if ($is64) { 56 } else { 32 }) -or $table + $size * $count -gt $bytes.Length) {
            throw "Invalid Android program table: $relative"
        }
        $hasInterpreter = $false
        $loadCount = 0
        for ($index = 0; $index -lt $count; $index++) {
            $entry = [int]($table + $index * $size)
            $type = [BitConverter]::ToUInt32($bytes,$entry)
            if ($type -eq 3) {
                $hasInterpreter = $true
                $start = if ($is64) { [int][BitConverter]::ToUInt64($bytes,$entry + $offsetAt) } else { [int][BitConverter]::ToUInt32($bytes,$entry + $offsetAt) }
                $length = if ($is64) { [int][BitConverter]::ToUInt64($bytes,$entry + $fileSizeAt) } else { [int][BitConverter]::ToUInt32($bytes,$entry + $fileSizeAt) }
                if ($start + $length -gt $bytes.Length -or [Text.Encoding]::ASCII.GetString($bytes,$start,$length).TrimEnd([char]0) -ne $expectedInterpreter) {
                    throw "Oracle input has a non-Android interpreter: $relative"
                }
            }
            if ($type -ne 1) { continue }
            $loadCount++
            $alignment = if ($is64) { [BitConverter]::ToUInt64($bytes,$entry + $alignmentAt) } else { [BitConverter]::ToUInt32($bytes,$entry + $alignmentAt) }
            $offset = if ($is64) { [BitConverter]::ToUInt64($bytes,$entry + $offsetAt) } else { [BitConverter]::ToUInt32($bytes,$entry + $offsetAt) }
            $address = if ($is64) { [BitConverter]::ToUInt64($bytes,$entry + $addressAt) } else { [BitConverter]::ToUInt32($bytes,$entry + $addressAt) }
            if ($alignment -lt 16384 -or $offset % 16384 -ne $address % 16384) {
                throw "Oracle input lacks 16 KiB LOAD compatibility: $relative"
            }
        }
        if ($loadCount -eq 0) { throw "Oracle native input lacks LOAD segments: $relative" }
        if ($relative.StartsWith('bin/') -and -not $hasInterpreter) { throw "Oracle executable lacks Android interpreter: $relative" }
        $dynamic = (& $ReadElf --dynamic $file.FullName 2>&1) -join "`n"
        if ($LASTEXITCODE -ne 0) { throw "Cannot inspect ELF dependencies: $relative" }
        foreach ($match in [regex]::Matches($dynamic,'\(NEEDED\).*?\[([^\]]+)\]')) {
            if ($match.Groups[1].Value -notin $publicLibraries) {
                throw "Unpackaged or private Android dependency $($match.Groups[1].Value): $relative"
            }
        }
        Copy-Item -LiteralPath $file.FullName -Destination (Join-Path $native $nativeNames[$relative]) -Force
    } else {
        $data.Add($file)
    }
    $digests.Add($relative + ':' + (Get-FileHash -LiteralPath $file.FullName).Hash.ToLowerInvariant())
}
$id = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($digests -join "`n"))).ToLowerInvariant()
$manifest = @{
    version = 1
    id = "$Abi-$id"
    serverVersion = '8.4.6'
    api = 28
    sourceSha256 = 'a1e523dc8be96d18a5ade106998661285ca01b6f5b46c08b2654110e40df2fb7'
    opensslSha256 = 'c9489d2abcf943cdc8329a57092331c598a402938054dc3a22218aea8a8ec3bf'
    inputs = @($digests.ToArray())
} | ConvertTo-Json -Depth 4 -Compress
[IO.File]::WriteAllText((Join-Path $assets "mysql-$Abi.json"),$manifest,[Text.UTF8Encoding]::new($false))
$zipPath = Join-Path $assets "mysql-$Abi.zip"
if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath }
$zip = [IO.Compression.ZipFile]::Open($zipPath,[IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($file in $data) {
        $relative = [IO.Path]::GetRelativePath($Runtime,$file.FullName).Replace('\','/')
        [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip,$file.FullName,$relative) | Out-Null
    }
} finally { $zip.Dispose() }
Write-Output "Android Oracle ${Abi}: $($nativeNames.Count) native files, $($data.Count) resource files; $zipPath"
