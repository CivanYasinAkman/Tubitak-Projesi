import sys, json, re
t = json.load(open(sys.argv[1], encoding="utf-8"))["tree"]
pat = re.compile(r"^(ACOLITE-LUT-202110/S2A_MSI/ACOLITE-LUT-202110-MOD[12]-\d{4}mb_S2A_MSI\.nc"
                 r"|RSKY-202102/S2A_MSI/ACOLITE-RSKY-202102-82W-MOD[12]_S2A_MSI\.nc"
                 r"|SKYDOME/S2A_MSI/ACOLITE-FFSS-202511-82W-\w+_S2A_MSI\.nc)$")
for x in t:
    if x["type"] == "blob" and pat.match(x["path"]):
        print(x["path"] + "\t" + str(x["size"]))
