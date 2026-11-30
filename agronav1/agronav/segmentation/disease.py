import io, os, torch
from torchvision import models, transforms
from PIL import Image

class DiseaseModel:
    def __init__(self,checkpoint):
        self.checkpoint=checkpoint;self.model=None;self.classes=[]
        self.transform=transforms.Compose([
            transforms.Resize((224,224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[.485,.456,.406],std=[.229,.224,.225])
        ])
        if os.path.exists(checkpoint):
            try:self.load()
            except Exception as e:print("Disease model loading failed:",e)
        else:print("Missing models/best_model.pth; classifier disabled.")
    def load(self):
        ck=torch.load(self.checkpoint,map_location="cpu",weights_only=False)
        self.classes=ck.get("classes",[])
        n=ck.get("num_classes",len(self.classes))
        model=models.mobilenet_v3_small(weights=None)
        model.classifier[3]=torch.nn.Linear(model.classifier[3].in_features,n)
        sd=ck.get("model_state_dict",ck)
        model.load_state_dict(sd)
        model.eval()
        self.model=model
        print(f"Plant classifier loaded: {n} classes.")
    def predict_bytes(self,data):
        if self.model is None:raise RuntimeError("Classifier unavailable: put best_model.pth in models/")
        img=Image.open(io.BytesIO(data)).convert("RGB")
        x=self.transform(img).unsqueeze(0)
        with torch.no_grad():p=torch.softmax(self.model(x)[0],dim=0)
        idx=int(torch.argmax(p));return {"class":self.classes[idx] if idx<len(self.classes) else str(idx),"confidence":float(p[idx]),"top5":[{"class":self.classes[i] if i<len(self.classes) else str(i),"confidence":float(p[i])} for i in torch.topk(p,min(5,len(p))).indices]}
