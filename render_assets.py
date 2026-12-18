"""Optional figure/preview regeneration: pip install matplotlib playwright."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).parent
rows=list(csv.DictReader((ROOT/"results/trajectory.csv").open()))
fig,axes=plt.subplots(1,3,figsize=(11.5,3.3),layout="constrained")
colors={"task":"#497bc5","fixed":"#bd7a1b","hclm":"#007e72"}
labels={"task":"Task-only","fixed":"Fixed entropy","hclm":"HCLM"}
for ax,key,title in zip(axes,("loss","entropy","risk"),("Task loss","Entropy (nats / coordinate)","Protected risk")):
    for mode,color in colors.items():
        r=[v for v in rows if v["mode"]==mode]
        ax.plot([int(v["iteration"]) for v in r],[float(v[key]) for v in r],label=labels[mode],color=color,lw=2.4 if mode=="hclm" else 1.8)
    if key=="risk": ax.axhline(.24,color="#c74864",ls="--",label="Risk threshold τ")
    ax.set(title=title,xlabel="Attempted update");ax.grid(alpha=.22);ax.spines[["top","right"]].set_visible(False)
    ax.legend(fontsize=8,frameon=False)
fig.suptitle("HCLM | Synthetic governed-learning experiment",fontweight="bold",fontsize=13)
fig.savefig(ROOT/"docs/trajectories.png",dpi=145,bbox_inches="tight")
plt.close(fig)

if __name__=="__main__":
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=__import__("os").environ.get("CHROMIUM_PATH"),args=["--no-sandbox"])
        page=browser.new_page(viewport={"width":1440,"height":1200},device_scale_factor=1)
        errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto((ROOT/"docs/index.html").as_uri())
        page.locator("#mechanism").screenshot(path=str(ROOT/"docs/hclm-flow.png"))
        page.locator("#geometry").wait_for()
        page.locator(".geometry").screenshot(path=str(ROOT/"docs/feasible-preview.png"))
        page.locator("#run").click()
        page.wait_for_function("document.querySelector('#counter').textContent.includes('60 / 60')",timeout=12000)
        assert page.locator("#accepted").inner_text()=="6 / 60"
        assert page.locator("#held").inner_text()=="54 held"
        page.locator("#lab").screenshot(path=str(ROOT/"docs/lab-preview.png"))
        page.locator("#reset").click();page.locator("#step").click()
        assert page.locator("#counter").inner_text()=="Attempt 1 / 60"
        page.locator("#authorized").uncheck();page.locator("#step").click()
        assert "paused" in page.locator("#status").inner_text()
        page.locator("[data-preset='limited']").click()
        assert page.locator("#probe").input_value()=="x"
        with page.expect_download() as dl: page.locator("#download").click()
        assert dl.value.suggested_filename=="hclm-trajectory.csv"
        page.set_viewport_size({"width":390,"height":844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors,errors
        print("Browser tests passed: 60 steps, release pause, reset, probe, CSV, mobile width.")
        browser.close()
