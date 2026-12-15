# Use the same AVIF and WebP encoders and shared canopy layout on every platform.
param([switch]$alternatives, [switch]$wide, [switch]$alpineOnly, [switch]$thumbnailsOnly,
      [string[]]$variants)
$ErrorActionPreference = 'Stop'
$catalog = (Get-Content -Raw "$PSScriptRoot/../viewer/catalog.json" | ConvertFrom-Json).id
$sites = @('alpine')
$flags = @('--camera', 'portrait')
if ($thumbnailsOnly) {
    $flags = @('--thumbnails-only')
    $sites = $catalog
} elseif ($wide -or $alternatives) {
    if ($wide) { $flags = @('--camera', 'wide') }
    if (-not $alpineOnly) {
        if ($variants) { $sites = $variants }
        elseif ($wide) { $sites = $catalog }
        else { $sites = $catalog | Where-Object { $_ -ne 'alpine' } }
    }
}
& python "$PSScriptRoot/pack_landscapes.py" @flags @sites
if ($LASTEXITCODE -ne 0) { throw "Could not pack scene assets" }
