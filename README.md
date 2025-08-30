# QR Code Maker

برای ساخت QR کد PNG/SVG با لوگو و حالت گروهی.
استفاده نمونه:

python qr_maker.py --text "https://example.com" --out output/myqr.png
python qr_maker.py --text "Hello" --svg --out output/hello.svg
python qr_maker.py --text "https://github.com" --logo examples/logo.png --logo-size 0.2 --out output/gh.png
python qr_maker.py --batch-csv examples/batch.csv --outdir output
