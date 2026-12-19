# Energiprosjektet

En åpen nettside som gir et helhetlig bilde av det norske kraftmarkedet, med transparente
statistiske modeller bak hver graf.

- Plan og bakgrunn: [START.md](START.md)
- Retningslinjer for kodeagenten: [CLAUDE.md](CLAUDE.md)

## Kom i gang

```bash
uv sync                      # installer avhengigheter
uv run pre-commit install    # slå på git-hooks (én gang)
uv run pytest                # tester
quarto preview site          # forhåndsvis nettsiden lokalt
```
