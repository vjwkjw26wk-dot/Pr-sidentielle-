-- Divs ::: {.encadre titre="..."} → environnements tcolorbox (encadre, conclusion, limite)
function Div(el)
  for _, cl in ipairs({"encadre", "conclusion", "limite"}) do
    if el.classes:includes(cl) then
      local t = el.attributes["titre"] or ""
      local out = { pandoc.RawBlock("latex", "\\begin{" .. cl .. "}{" .. t .. "}") }
      for _, b in ipairs(el.content) do table.insert(out, b) end
      table.insert(out, pandoc.RawBlock("latex", "\\end{" .. cl .. "}"))
      return out
    end
  end
end
