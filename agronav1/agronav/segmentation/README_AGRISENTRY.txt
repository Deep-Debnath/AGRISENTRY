
# AgriSentry integration (install INSIDE your existing `agronav/segmentation/` folder)

Extract this ZIP into your existing AgroNav `segmentation` folder (the folder shown in your screenshot, containing `agronav_mobilenetv3.py`, `checkpoint/`, `configs/`, `mmseg/`, etc.). Choose merge/extract here; do not overwrite the existing files unless prompted for the newly added filenames.

The expected layout after extraction:
```
Downloads/agronav/segmentation/
  app.py
  navigation.py
  disease.py
  requirements-agrisentry.txt
  templates/index.html
  models/best_model.pth
  agronav_mobilenetv3.py     (existing)
  checkpoint/
    mobilenetv3.pth         (existing AgroNav checkpoint)
  configs/ ...               (existing)
  mmsegmentation_egg-info/... (existing)
```
Copy your PlantVillage model `best_model.pth` into `segmentation/models/best_model.pth`. Keep the AgroNav checkpoint at `segmentation/checkpoint/mobilenetv3.pth`.

## Run from segmentation directory
```bash
cd ~/Downloads/agronav/segmentation
python3 -m venv .venv-agrisentry
source .venv-agrisentry/bin/activate
pip install -r requirements-agrisentry.txt
python app.py
```
Open `http://127.0.0.1:5000`.

**MMSeg / MMCV:** your existing AgroNav installation may use a specific legacy environment. Avoid installing the requirements into the environment used for existing AgroNav unless you have verified compatibility; PyTorch/mmcv/mmseg version compatibility is particularly important. Install these additions in an environment compatible with your existing AgroNav dependencies.

Wi-Fi: connect to ESP32 AP `AGRISENTRY-TEST`, password `agrisentry123`.

Safety: wheels lifted and pump supply disconnected during initial tests. Navigation requires a compatible AgroNav model/config/checkpoint and refuses to run if loading fails. The PlantVillage classifier is experimental and its validation performance is not a guarantee of field performance.
