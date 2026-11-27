<#
.SYNOPSIS
  Instala as skills CDM no Claude Code, Codex e/ou Antigravity (Windows).

.EXAMPLE
  # Direto do GitHub, todas as skills em todos os agentes:
  & ([scriptblock]::Create((irm https://raw.githubusercontent.com/cdm-contabilidade/cdm-skills/main/install.ps1)))

.EXAMPLE
  # Só no Codex, só uma skill:
  & ([scriptblock]::Create((irm https://raw.githubusercontent.com/cdm-contabilidade/cdm-skills/main/install.ps1))) -Agent codex -Skill cdm-fullstack-starter

.EXAMPLE
  # De um clone local, dentro de um projeto (skills do workspace):
  .\install.ps1 -Agent all -Scope project -Project C:\caminho\do\projeto
#>
param(
    [ValidateSet("all", "claude", "codex", "antigravity")]
    [string[]]$Agent = @("all"),
    [string]$Skill = "all",
    [ValidateSet("user", "project")]
    [string]$Scope = "user",
    [string]$Project = (Get-Location).Path,
    [string]$Ref = "main"
)
$ErrorActionPreference = "Stop"
$repo = "cdm-contabilidade/cdm-skills"

# 1. Origem: o clone local (se o script está nele) ou o zip do GitHub.
$origem = $null
if ($PSScriptRoot -and (Test-Path -LiteralPath (Join-Path $PSScriptRoot "skills"))) {
    $origem = Join-Path $PSScriptRoot "skills"
} else {
    $tmp = Join-Path ([IO.Path]::GetTempPath()) ("cdm-skills-" + [guid]::NewGuid())
    New-Item -ItemType Directory -Force $tmp | Out-Null
    $zip = Join-Path $tmp "repo.zip"
    Write-Host "Baixando $repo ($Ref)..."
    Invoke-WebRequest -UseBasicParsing "https://github.com/$repo/archive/refs/heads/$Ref.zip" -OutFile $zip
    Expand-Archive -LiteralPath $zip -DestinationPath $tmp -Force
    $origem = Join-Path (Get-ChildItem $tmp -Directory | Select-Object -First 1).FullName "skills"
}

# 2. Quais skills.
$todas = Get-ChildItem -LiteralPath $origem -Directory | Where-Object { Test-Path (Join-Path $_.FullName "SKILL.md") }
$escolhidas = if ($Skill -eq "all") { $todas } else { $todas | Where-Object Name -eq $Skill }
if (-not $escolhidas) { throw "Skill '$Skill' nao encontrada. Disponiveis: $($todas.Name -join ', ')" }

# 3. Destinos por agente.
$userHome = [Environment]::GetFolderPath("UserProfile")
$destinos = @{
    user = @{
        claude      = @(Join-Path $userHome ".claude\skills")
        codex       = @(Join-Path $userHome ".codex\skills")
        antigravity = @((Join-Path $userHome ".gemini\config\skills"), (Join-Path $userHome ".gemini\antigravity\skills"))
    }
    project = @{
        claude      = @(Join-Path $Project ".claude\skills")
        codex       = @(Join-Path $Project ".agents\skills")
        antigravity = @(Join-Path $Project ".agents\skills")
    }
}
$agentes = if ($Agent -contains "all") { @("claude", "codex", "antigravity") } else { $Agent }

# 4. Copia (substitui a versao anterior de cada skill, sem tocar nas outras).
$feitos = @{}
foreach ($a in $agentes) {
    foreach ($base in $destinos[$Scope][$a]) {
        if ($feitos.ContainsKey($base)) { continue }
        $feitos[$base] = $true
        # Caminho legado do Antigravity: só atualiza se já existir (evita a skill aparecer duas vezes).
        if ($base -like "*\.gemini\antigravity\skills" -and -not (Test-Path -LiteralPath $base)) { continue }
        New-Item -ItemType Directory -Force $base | Out-Null
        foreach ($s in $escolhidas) {
            $alvo = Join-Path $base $s.Name
            if (Test-Path -LiteralPath $alvo) { Remove-Item -Recurse -Force -LiteralPath $alvo }
            Copy-Item -Recurse -LiteralPath $s.FullName -Destination $alvo
            Get-ChildItem -LiteralPath $alvo -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
            Write-Host ("  {0,-12} {1}" -f $a, $alvo) -ForegroundColor Green
        }
    }
}
Write-Host "Pronto. Reinicie o agente para ele carregar as skills." -ForegroundColor Green
