-- Encadrés pédagogiques : ::: {.notion titre="..."} ... ::: → environnements tcolorbox (entete.tex)
local ENV = {notion = true, attention = true, audit = true, lecture = true, retenir = true}
function Div(el)
  local cls = el.classes[1]
  if cls and ENV[cls] then
    local titre = el.attributes["titre"] or ""
    local out = {pandoc.RawBlock("latex", "\\begin{" .. cls .. "}{" .. titre .. "}")}
    for _, b in ipairs(el.content) do table.insert(out, b) end
    table.insert(out, pandoc.RawBlock("latex", "\\end{" .. cls .. "}"))
    return out
  end
end
