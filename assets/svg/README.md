# Vector faction icons (preferred over the 64 px PNGs in ../icons)

Put one file per faction here, named after its slug in `data/factions.json`: `necrons.svg`, `space-marines.svg`, ...
These are the source vector icons (wh40k-icon) the card backs were designed from. No script reads them any more; kept as source art and for the licence credit.


## Source and licence
Icons come from https://certseeds.github.io/wh40k-icon/ (https://github.com/Certseeds/wh40k-icon) by Certseeds, shitake, farvig,
licensed CC-BY-NC-SA-4.0 AND AGPL-3.0-or-later AND OFL-1.1-RFN. Non-commercial use, attribution required, share-alike.
Warhammer 40,000 imagery is (c) Games Workshop.

## Local edits and mapping
* `thousand-sons.svg`: removed empty `fill=""` attributes (cairosvg rendered the icon blank).
* Files renamed to faction slugs from wh40k-icon names: space-marines=adeptus-astartes, chaos-space-marines=heretic-astartes, chaos-knights=questor-traitoris, aeldari=asuryani, drukhari=dark-eldar, agents-of-the-imperium=inquisition-01, emperors-children=emperors-children-1, world-eaters=world-eaters-1, necrons=necrons-dark (coffin frame kept), tau-empire=tau-sept, core=elites (not a faction icon; chosen by the user).
