-- Leest de boeken in canonieke volgorde in: elk boek waarvan latex/boeken/<slug>.tex bestaat,
-- en de psalmen uit latex/boeken/psalmen/psalm<NNN>.tex (1..151). Een nieuw boek of een nieuwe
-- psalm verschijnt dus vanzelf in bijbel.tex. (Volgorde = BOOKS in bijbel.py.)
local OT = {"genesis","exodus","leviticus","numeri","deuteronomium","jozua","richteren","ruth",
  "1-samuel","2-samuel","1-koningen","2-koningen","1-kronieken","2-kronieken","ezra","nehemia",
  "esther","job","psalmen","spreuken","prediker","hooglied","jesaja","jeremia","klaagliederen",
  "ezechiel","daniel","hosea","joel","amos","obadja","jona","micha","nahum","habakuk","sefanja",
  "haggai","zacharia","maleachi"}
local NT = {"matteus","marcus","lucas","johannes","handelingen","romeinen","1-korintiers",
  "2-korintiers","galaten","efeziers","filippenzen","kolossenzen","1-tessalonicenzen",
  "2-tessalonicenzen","1-timoteus","2-timoteus","titus","filemon","hebreeen","jakobus","1-petrus",
  "2-petrus","1-johannes","2-johannes","3-johannes","judas","openbaring"}

local function exists(f)
  local h = io.open(f, "r")
  if h then h:close() return true end
  return false
end

local function psalms()
  local any = false
  for n = 1, 151 do
    local f = string.format("boeken/psalmen/psalm%03d.tex", n)
    if exists(f) then
      if not any then tex.sprint("\\boek{Psalmen}") any = true end
      tex.sprint("\\input{" .. f .. "}")
    end
  end
end

function bijbel_boeken(deel)
  local list = deel == "OT" and OT or NT
  for _, slug in ipairs(list) do
    if slug == "psalmen" then
      psalms()
    elseif exists("boeken/" .. slug .. ".tex") then
      tex.sprint("\\input{boeken/" .. slug .. ".tex}")
    end
  end
end
