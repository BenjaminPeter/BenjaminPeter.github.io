# Peter 2019 annotated companion

From the project root, build a fresh copy with Python 3.10 or newer:

```sh
python annotation/build.py --output /tmp/peter-2019-site --zip /tmp/peter-2019-site.zip
```

Open `index.html` inside the output folder. The builder requires the project’s published PDFs, saved plots, figure manifest, result tables and workflow ZIP. It packages existing results and does not rerun EEMS or FEEMS.

The frontend reuses the Peter, Wegmann and Excoffier (2010) reader and reference styles. The article XML was obtained from the Europe PMC full-text service for PMC7086171 under CC BY 4.0. The reader reproduces the abstract, main text and Materials and Methods. `claims.json` contains the first-person editorial annotations. `trace.py` supplies sources, assumptions, and claim connections. `overview.json` holds the first-person overview text, and `supplement-legends.json` holds the captions transcribed from the published supplement.
