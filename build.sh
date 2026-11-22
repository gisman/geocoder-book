.venv/bin/activate
python3 build_manual.py

cp -R manual /home/gisman/projects/geocoder-dj/geocode/templates
mkdir -p /home/gisman/projects/geocoder-dj/static/manual
mv /home/gisman/projects/geocoder-dj/geocode/templates/manual/assets /home/gisman/projects/geocoder-dj/static/manual/assets
