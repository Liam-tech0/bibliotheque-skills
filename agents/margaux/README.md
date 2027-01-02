# Margaux, agent marketing

Un agent pour Claude Code qui aide à préparer un lancement : positionnement, textes du site, offre, campagne, quiz, e-mails de prospection. Il écrit, tu relis, et c'est toi qui publies.

J'ai créé l'agent (`margaux.md`). **Les sept skills qu'il utilise ne sont pas de moi** : ils viennent de [wondelai/skills](https://github.com/wondelai/skills), sous licence MIT. Chacun reprend la méthode d'un livre.

| Skill | Livre | Sert à |
|---|---|---|
| [obviously-awesome](https://github.com/wondelai/skills/tree/main/obviously-awesome) | Obviously Awesome, April Dunford | Se positionner |
| [storybrand-messaging](https://github.com/wondelai/skills/tree/main/storybrand-messaging) | Building a StoryBrand, Donald Miller | Écrire un message clair |
| [contagious](https://github.com/wondelai/skills/tree/main/contagious) | Contagious, Jonah Berger | Donner envie de partager |
| [made-to-stick](https://github.com/wondelai/skills/tree/main/made-to-stick) | Made to Stick, Chip et Dan Heath | Rendre une idée mémorable |
| [scorecard-marketing](https://github.com/wondelai/skills/tree/main/scorecard-marketing) | Scorecard Marketing, Daniel Priestley | Trouver des clients avec un quiz |
| [predictable-revenue](https://github.com/wondelai/skills/tree/main/predictable-revenue) | Predictable Revenue, Aaron Ross | Contacter des entreprises par e-mail |
| [hundred-million-offers](https://github.com/wondelai/skills/tree/main/hundred-million-offers) | $100M Offers, Alex Hormozi | Construire une offre |

## Installer

Les skills d'abord, depuis le dépôt de leur auteur :

```bash
git clone --depth 1 https://github.com/wondelai/skills wondelai-skills
mkdir -p ~/.claude/skills ~/.claude/agents
cd wondelai-skills
cp -R obviously-awesome storybrand-messaging contagious made-to-stick scorecard-marketing predictable-revenue hundred-million-offers ~/.claude/skills/
cd ..
```

Puis l'agent :

```bash
git clone --depth 1 https://github.com/Liam-tech0/bibliotheque-skills
cp bibliotheque-skills/agents/margaux/margaux.md ~/.claude/agents/
```

Ouvre une nouvelle session de Claude Code et demande par exemple : « Demande à Margaux de trouver le positionnement de mon projet ».

## À savoir

- Les règles françaises citées dans l'agent sont des rappels, pas un avis juridique.
- Les skills sont en anglais, l'agent répond en français.
- Lis les fichiers avant de les installer, comme pour tout skill trouvé sur Internet.
