#!/bin/bash
# Erzeugt Installer.luau aus den Quelldateien
cd "$1"
emit() { # name class parentExpr file
  printf 'make(%s, "%s", "%s", [=====[\n' "$3" "$2" "$1"
  sed 's/^--!strict$//' "$4"
  printf ']=====])\n\n'
}
{
cat <<'H'
-- Frost-Leviathan Installer
-- Den GESAMTEN Inhalt dieser Datei in Roblox Studio in die Befehlsleiste (View > Command Bar) einfügen und Enter drücken.
-- Erstellt alle Skripte an der richtigen Stelle. Vorhandene Leviathan-Skripte werden ersetzt.
local RS = game:GetService("ReplicatedStorage")
local SSS = game:GetService("ServerScriptService")
local SPS = game:GetService("StarterPlayer"):WaitForChild("StarterPlayerScripts")
local old = RS:FindFirstChild("Leviathan")
local keptMeshes = old and old:FindFirstChild("Meshes")
if keptMeshes then keptMeshes.Parent = nil end
if old then old:Destroy() end
for _, p in { SSS, SPS } do for _, n in { "LeviathanServer", "LeviathanClient" } do local o = p:FindFirstChild(n) if o then o:Destroy() end end end
local folder = Instance.new("Folder") folder.Name = "Leviathan" folder.Parent = RS
if keptMeshes then keptMeshes.Parent = folder end -- importierte Meshes bleiben erhalten
local function make(parent, class, name, source)
	local s = Instance.new(class) s.Name = name s.Source = source s.Parent = parent
end
H
emit Config ModuleScript folder ReplicatedStorage/Leviathan/Config.luau
emit Path ModuleScript folder ReplicatedStorage/Leviathan/Path.luau
emit MeshLayout ModuleScript folder ReplicatedStorage/Leviathan/MeshLayout.luau
emit Body ModuleScript folder ReplicatedStorage/Leviathan/Body.luau
emit LeviathanServer Script SSS ServerScriptService/LeviathanServer.server.luau
emit LeviathanClient LocalScript SPS StarterPlayerScripts/LeviathanClient.client.luau
cat <<'F'
if not workspace:FindFirstChild("LeviathanArea", true) then
	warn("[Leviathan] Installiert! Jetzt noch einen Part 'LeviathanArea' über die Scholle legen (siehe Anleitung).")
else
	print("[Leviathan] Installiert! Drück auf Play, er kommt nach ein paar Sekunden.")
end
F
} > Installer.luau
