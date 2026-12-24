# Fonts used by the template

The zip files here hold the Chinese fonts that PDFs use when you choose them. The template unpacks a font the first time it is needed. Smaller copies for slides and web pages, and the English fonts, are in `_extensions/tang/fonts/`.

Every font below is free to use and share. All use the [SIL Open Font License 1.1](OFL.txt), except Huiwen Mincho, whose font file says it is in the public domain.

## Changed and renamed

These were cut down to common characters. They have new names because some licenses do not let a changed font keep its original name.

| Name here | Made from | Copyright |
|---|---|---|
| Tang Condensed Song | [Chill Jinshu Song Compact](https://github.com/Warren2060/ChillJinshuSong) | © 2023 ChillType, with Reserved Font Name 'Jinshu'. © 2017-2022 Adobe, with Reserved Font Name 'Source'. |
| Tang Woodblock Song | [Xiangcui Kesong](https://github.com/Miiiller/Xiangcui-Kesong) | The font file has no copyright line. See the project page. |
| Tang Heavy Brush | [XuanZongTi](https://github.com/kaonashi-tyc/Zi-XuanZongTi) | © 2017-2024 Adobe, with Reserved Font Name 'Source'. See also the project page. |
| Tang Fangsong | [Zhuque Fangsong](https://github.com/TrionesType/zhuque) | Copyright 2023 JadeFoci |
| Tang Letterpress | [Huiwen Mincho](https://zhuanlan.zhihu.com/p/344103391) | Public domain |

## Included in the template

| Font | Copyright |
|---|---|
| Alegreya | Copyright 2011 The Alegreya Project Authors (https://github.com/huertatipografica/Alegreya) |
| Caudex | Copyright (c) 2011 Hjort Nidudsson |
| Cinzel | Copyright 2020 The Cinzel Project Authors (https://github.com/NDISCOVER/Cinzel) |
| Cormorant Garamond | Copyright 2015 The Cormorant Project Authors (https://github.com/CatharsisFonts/Cormorant) |
| Crimson Pro | Copyright 2018 The Crimson Pro Project Authors (https://github.com/Fonthausen/CrimsonPro) |
| EB Garamond | Copyright 2017 The EB Garamond Project Authors (https://github.com/octaviopardo/EBGaramond12) |
| Instrument Serif | Copyright 2022 The Instrument Serif Project Authors (https://github.com/Instrument/instrument-serif) |
| Kaushan Script | Copyright (c) 2011 Pablo Impallari and Igino Marini, with Reserved Font Name Kaushan Script |
| Lato | Copyright (c) 2011-2015 tyPoland Lukasz Dziedzic, with Reserved Font Name "Lato" |
| Quattrocento Sans | Copyright (c) 2011 Pablo Impallari, Igino Marini and Brenda Gallo, with a Reserved Font Name |
| Source Serif 4 | © 2014-2023 Adobe, with Reserved Font Name 'Source' |
| Yuji Boku | Copyright 2021 The Yuji Project Authors (https://github.com/Kinutafontfactory/Yuji) |

## Downloaded when needed

Ma Shan Zheng, LXGW WenKai TC, Zhi Mang Xing and Noto Serif SC are not stored here. PDFs download them once from Google's font repositories. Slides and web pages load them, and most of the other fonts, from jsDelivr.

## Rebuild

`python scripts/build_fonts.py <folder of original fonts>` makes all of these files again.
