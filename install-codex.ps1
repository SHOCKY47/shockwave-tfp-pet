# One-line installer for Codex Desktop (Windows PowerShell)
$ErrorActionPreference = "Stop"
$Dest = Join-Path $env:USERPROFILE ".codex\pets"
$BaseUrl = "https://raw.githubusercontent.com/SHOCKY47/shockwave-tfp-pet/main/pets/codex-v2"
$Slugs = @(
  "shockwave-tfp-06-deep-indigo",
  "shockwave-tfp-05-deep-navy",
  "shockwave-tfp-04-worn-metal"
)

New-Item -ItemType Directory -Force -Path $Dest | Out-Null
foreach ($slug in $Slugs) {
  $target = Join-Path $Dest $slug
  Write-Host "Installing $slug -> $target ..."
  New-Item -ItemType Directory -Force -Path $target | Out-Null
  Invoke-WebRequest -UseBasicParsing "$BaseUrl/$slug/pet.json" -OutFile (Join-Path $target "pet.json")
  Invoke-WebRequest -UseBasicParsing "$BaseUrl/$slug/spritesheet.webp" -OutFile (Join-Path $target "spritesheet.webp")
}

Write-Host "`nDone! Restart or refresh Codex Desktop pet picker to select Shockwave (TFP)."
