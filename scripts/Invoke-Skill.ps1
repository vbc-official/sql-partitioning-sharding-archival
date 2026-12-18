<#
.SYNOPSIS
PowerShell runner for standalone skill repository sql-partitioning-sharding-archival.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/sql-partitioning-sharding-archival'
)

$ErrorActionPreference = 'Stop'
$SkillId = '058'
$SkillSlug = 'sql-partitioning-sharding-archival'
$RepoUrl = 'https://github.com/vbc-official/sql-partitioning-sharding-archival.git'

$RequiredInputs = @(
    @{ Field = 'Table Schema & Growth Rate'; Detail = 'Current row count, daily/monthly GB growth, and retention window.' },
    @{ Field = 'Query Filter Patterns'; Detail = 'Whether queries consistently filter by time (created_at) or tenant (tenant_id).' },
    @{ Field = 'Archival Destination'; Detail = 'Cold object storage (Parquet on S3/GCS) vs instant drop.' },
    @{ Field = 'Engine & Extensions'; Detail = 'PostgreSQL version, pg_partman availability, or Citus/Vitess target.' }
)
$Checklist = @(
    'Declarative PARTITION BY DDL with aligned PK/UNIQUE keys and local indexes.',
    'Automated partition pre-creation and CONCURRENTLY detach/archive runbook.',
    'EXPLAIN output confirming partition pruning on core queries.',
    'Sharding key alignment checklist (if horizontal scale is planned).'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Table Partitioning, Retention Archival, and Sharding Readiness'
            Category = 'Database & SQL Engineering'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
