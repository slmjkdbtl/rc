.PHONY: clean

~/Library/Fonts/Pixel.ttf: Pixel.ttf
	install -m 644 $< $@

Pixel.ttf: merge.py ProggySquare.ttf fusion-pixel-10px-monospaced-zh_hans.ttf
	fontforge -lang=py -script merge.py

clean:
	rm -f Pixel.ttf ~/Library/Fonts/Pixel.ttf
