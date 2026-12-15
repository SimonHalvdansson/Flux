# After running export_hillside.py, run from the repository root with ffmpeg on PATH.
param([string]$ffmpeg = 'ffmpeg', [switch]$alternatives, [switch]$wide, [switch]$alpineOnly, [switch]$thumbnailsOnly,
      [ValidateSet('city','hydro','beacon','wind')][string[]]$variants = @('city','hydro','beacon','wind'))
$ErrorActionPreference = 'Stop'
function Write-SceneThumbnail([string]$site) {
    $source = if ($site -eq 'alpine') { 'build/mobile' } else { "build/mobile/$site" }
    New-Item -ItemType Directory -Force viewer/thumbnails | Out-Null
    $target = "viewer/thumbnails/$site.webp"
    $crop = 'scale=580:-2:flags=lanczos,crop=580:796'
    if ($site -eq 'wind') {
        # Rotors are separate animated geometry and absent from the mobile lighting pass.
        & $ffmpeg -loglevel error -y -i "$source/thumbnail.png" -vf $crop -frames:v 1 -c:v libwebp -quality 91 $target
    } else {
        & $ffmpeg -loglevel error -y -i "$source/hill_evening.png" -i "$source/wind_evening.png" -filter_complex "[0][1]overlay,$crop" -frames:v 1 -c:v libwebp -quality 91 $target
    }
    if ($LASTEXITCODE -ne 0) { throw "Gallery thumbnail failed for $site" }
}
if ($thumbnailsOnly) {
    foreach ($site in (Get-Content -Raw viewer/catalog.json | ConvertFrom-Json)) {
        Write-SceneThumbnail $site.id
    }
    return
}
if ($wide) {
    $sites = @('') + $variants
    if ($alpineOnly) { $sites = @('') }
    elseif ($PSBoundParameters.ContainsKey('variants')) { $sites = $variants }
    foreach ($variant in $sites) {
        $folder = if ($variant) { "$variant/wide" } else { 'wide' }
        $target = "app/src/main/assets/hillside/$folder"
        $source = "build/mobile/$folder"
        New-Item -ItemType Directory -Force $target | Out-Null
        Copy-Item "$source/*.mesh" $target
        if ($variant -in 'hydro','beacon','wind') { Copy-Item "$source/water.mask" $target }
        foreach ($name in 'night','dawn','day','evening','dusk') {
            & $ffmpeg -loglevel error -y -i "$source/hill_$name.png" -c:v libwebp -quality 86 -compression_level 4 -pix_fmt yuv420p "$target/$name.webp"
            if ($LASTEXITCODE -ne 0) { throw 'Lighting export failed' }
            & $ffmpeg -loglevel error -y -i "$source/wind_$name.png" -c:v libwebp -quality 86 -compression_level 4 -pix_fmt yuva420p "$target/wind_$name.webp"
            if ($LASTEXITCODE -ne 0) { throw 'Foliage export failed' }
        }
    }
    return
}
if ($alternatives) {
    foreach ($variant in $variants) {
        $target = "app/src/main/assets/hillside/$variant"
        $source = "build/mobile/$variant"
        New-Item -ItemType Directory -Force $target | Out-Null
        Copy-Item "$source/*.mesh" $target
        if ($variant -ne 'city') { Copy-Item "$source/water.mask" $target }
        foreach ($name in 'night','dawn','day','evening','dusk') {
            & $ffmpeg -loglevel error -y -i "$source/hill_$name.png" -c:v libwebp -quality 91 -compression_level 5 -pix_fmt yuv420p "$target/$name.webp"
            if ($LASTEXITCODE -ne 0) { throw 'Lighting export failed' }
            & $ffmpeg -loglevel error -y -i "$source/wind_$name.png" -vf 'crop=iw:ih-2*floor(ih*0.11):0:2*floor(ih*0.11)' -c:v libwebp -quality 91 -compression_level 4 -pix_fmt yuva420p "$target/wind_$name.webp"
            if ($LASTEXITCODE -ne 0) { throw 'Foliage export failed' }
        }
        if ($variant -eq 'wind') {
            & $ffmpeg -loglevel error -y -i "$source/thumbnail.png" -vf 'crop=iw:ih*0.285:0:ih*.293,scale=412:-2' -frames:v 1 -c:v libwebp -quality 89 "$target/preview.webp"
        } else {
            & $ffmpeg -loglevel error -y -i "$source/hill_evening.png" -i "$source/wind_evening.png" -filter_complex '[0][1]overlay,crop=iw:ih*0.285:0:ih*.343,scale=412:-2' -frames:v 1 -c:v libwebp -quality 89 "$target/preview.webp"
        }
        if ($LASTEXITCODE -ne 0) { throw 'Thumbnail failed' }
        Write-SceneThumbnail $variant
    }
    return
}
& $ffmpeg -loglevel error -y -i build/mobile/hill_evening.png -i build/mobile/wind_evening.png -filter_complex '[0][1]overlay,crop=iw:ih*0.285:0:ih*.343,scale=412:-2' -frames:v 1 -c:v libwebp -quality 89 app/src/main/assets/hillside/preview.webp
Write-SceneThumbnail 'alpine'
$target = 'app/src/main/res/drawable-nodpi'
foreach ($name in 'night','dawn','day','evening','dusk') {
    & $ffmpeg -loglevel error -y -i "build/mobile/hill_$name.png" -c:v libwebp -quality 91 -compression_level 6 -pix_fmt yuv420p "$target/hillside_$name.webp"
    if ($LASTEXITCODE -ne 0) { throw 'Lighting export failed' }
    # The first 22 percent is always clear sky.
    & $ffmpeg -loglevel error -y -i "build/mobile/wind_$name.png" -vf 'crop=iw:ih-2*floor(ih*0.11):0:2*floor(ih*0.11)' -c:v libwebp -quality 91 -compression_level 4 -pix_fmt yuva420p "$target/foliage_$name.webp"
    if ($LASTEXITCODE -ne 0) { throw 'Foliage export failed' }
}
New-Item -ItemType Directory -Force 'app/src/main/assets/hillside' | Out-Null
Copy-Item 'build/mobile/*.mesh' 'app/src/main/assets/hillside'
