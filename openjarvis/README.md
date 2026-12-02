# OpenJarvis — Windows setup

This directory provides a one-command Windows installer/launcher for the official OpenJarvis project.

## Install

Open PowerShell and run:

\`\`\`powershell
Set-ExecutionPolicy -Scope Process Bypass
. .\install-openjarvis.ps1
\`\`\`

The script uses the official OpenJarvis Windows installer documented by the project and does not copy or modify the upstream source.

Official project: https://github.com/open-jarvis/OpenJarvis

## Start

After installation:

\`\`\`powershell
jarvis
\`\`\`

For the graphical interface:

\`\`\`powershell
jarvis gui
\`\`\`

