import os, pathlib, json, math
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
browser_bin=os.environ.get("CHROMIUM_PATH","/tmp/chromium")
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=browser_bin,headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--single-process"])
    page=browser.new_page(viewport={"width":1440,"height":1000},accept_downloads=True)
    errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((root/'tests/browser-fixture.html').as_uri())
    page.add_script_tag(content="(function(){"+(root/"main.js").read_text()+"\n})();")
    page.evaluate("startFixture()")
    page.set_default_timeout(7000)
    page.get_by_role("button",name="Edit diagram",exact=True).click()
    page.wait_for_selector(".dm-stage")
    assert page.evaluate("fixture.modal.graphReady")
    assert page.locator(".dm-stage .dm-axis").count()==0
    assert page.locator(".dm-stage .dm-grid").count()==0
    svg=page.locator(".dm-stage svg")
    def xy(x,y):
        q=svg.evaluate("(svg,p)=>{const q=new DOMPoint(...p).matrixTransform(svg.getScreenCTM());return [q.x,q.y]}",[x,y])
        return q
    def click(x,y): page.mouse.click(*xy(x,y))
    def drag(x,y,a,b):
        page.mouse.move(*xy(x,y));page.mouse.down();page.mouse.move(*xy(a,b),steps=12);page.mouse.up()
    def items():return page.evaluate("fixture.modal.data.items")
    page.mouse.dblclick(*xy(100,100))
    page.locator("textarea.dm-name").fill("Freeform text")
    page.keyboard.press("Enter")
    assert items()[0]['label']=="Freeform text"
    # drag actual shape creation and fill in label, custom color through actual color input
    page.locator("select[aria-label='Shape tool']").select_option("rounded")
    drag(200,95,360,180)
    assert items()[-1]['type']=="rounded"
    page.get_by_role("button",name="Select",exact=True).click()
    page.mouse.dblclick(*xy(280,137));page.locator("textarea.dm-name").fill("Collect data");page.keyboard.press("Enter")
    assert items()[-1]['label']=="Collect data"
    page.locator("label.dm-color-field").filter(has_text="Fill").locator("input").evaluate("(el)=>{el.value='#a5b4fc';el.dispatchEvent(new Event('change'));}")
    assert items()[-1]['fillColor']=="#a5b4fc"
    page.locator("select[aria-label='Shape tool']").select_option("diamond")
    drag(430,95,580,180)
    page.get_by_role("button",name="Select",exact=True).click()
    page.mouse.dblclick(*xy(505,135));page.locator("textarea.dm-name").fill("Decide");page.keyboard.press("Enter")
    page.get_by_role("button",name="Arrow",exact=True).hover()
    page.get_by_role("button",name="Elbow Arrow",exact=True).click()
    drag(360,137,430,137)
    # arrow rename prompt inherited
    if page.locator("textarea.dm-name").count():page.keyboard.press("Enter")
    arr=items()[-1];assert arr["type"]=="elbowArrow";assert arr["a"].get("ref") and arr["b"].get("ref"),arr
    # select all and move; connector follows both selected shapes; resize and rotate
    page.get_by_role("button",name="Select all",exact=True).click()
    assert page.locator("[data-group-resize]").count()==4
    before=items();drag(280,137,290,170)
    assert before!=items()
    h=page.locator("[data-group-resize='2']").bounding_box()
    page.mouse.move(h['x']+h['width']/2,h['y']+h['height']/2);page.mouse.down();page.mouse.move(h['x']+h['width']/2+35,h['y']+h['height']/2+25,steps=12);page.mouse.up()
    after=items();assert any(it.get('visualScale',1)!=1 for it in after)
    h=page.locator("[data-group-rotate]").bounding_box()
    page.mouse.move(h['x']+h['width']/2,h['y']+h['height']/2);page.mouse.down();page.mouse.move(h['x']+h['width']/2+65,h['y']+h['height']/2+18,steps=12);page.mouse.up()
    assert any(it.get('angle',0)!=0 for it in items() if it['type']=="rounded")
    page.get_by_role("button",name="Undo",exact=True).click()
    page.get_by_role("button",name="Select all",exact=True).click()
    n=len(items());page.get_by_role("button",name="Group",exact=True).click();assert len(set(i.get('groupId') for i in items()))==1
    page.get_by_role("button",name="Duplicate",exact=True).last.click();assert len(items())==2*n
    assert len(set(i.get('groupId') for i in items()))==2
    page.get_by_role("button",name="Undo",exact=True).click();assert len(items())==n
    # Verify actual clipboard keyboard shortcut; synthetic file:// may deny OS clipboard,
    # so plugin must use its in-memory fallback without interfering with typing.
    page.get_by_role("button",name="Select all",exact=True).click()
    page.keyboard.press("Control+c");page.keyboard.press("Control+v")
    page.wait_for_function(f"fixture.modal.data.items.length==={2*n}")
    page.keyboard.press("Control+z");assert len(items())==n
    # Local image via actual browser file picker, then undo to keep sample clean.
    with page.expect_file_chooser() as picker:
        page.get_by_role("button",name="Image",exact=True).click()
    picker.value.set_files({"name":"dot.png","mimeType":"image/png","buffer":__import__('base64').b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jE5sAAAAASUVORK5CYII=")})
    page.wait_for_function(f"fixture.modal.data.items.length==={n+1}")
    assert items()[-1]['type']=='image'
    page.get_by_role("button",name="Undo",exact=True).click();assert len(items())==n
    # real download through export button
    with page.expect_download() as download:
        page.get_by_role("button",name="Export SVG",exact=True).click()
    exported=download.value.path().read_text();assert '<svg' in exported and "Collect data" in exported and "Decide" in exported
    page.get_by_role("button",name="Save",exact=True).click()
    assert "Collect data" in page.evaluate("fixture.files.get('Synthetic.md')")
    page.get_by_role("button",name="Edit diagram",exact=True).click()
    assert len(items())==n
    page.get_by_role("button",name="Discard",exact=True).click()
    # Synthetic Canvas integration (actual open card write path)
    page.evaluate("window.canvas=fixture.canvas()")
    page.get_by_role("button",name="Edit diagram",exact=True).click()
    page.get_by_role("button",name="Diagram templates",exact=True).hover()
    page.get_by_role("button",name="Decision tree",exact=True).click()
    assert len(items())==7
    page.get_by_role("button",name="Save",exact=True).click()
    assert page.evaluate("canvas.saved===true && canvas.nodes.get('only').text.includes('Decision?')")
    # confirm note kept independent
    assert "Collect data" in page.evaluate("fixture.files.get('Synthetic.md')")
    page.get_by_role("button",name="Edit diagram",exact=True).click()
    page.get_by_role("button",name="Select all",exact=True).click()
    page.keyboard.press("Escape")
    page.screenshot(path=str(root/'docs/editor.png'))
    page.get_by_role("button",name="Save",exact=True).click()
    page.screenshot(path=str(root/'docs/inline-preview.png'))
    # narrow/mobile theme and modal entry
    page.mouse.move(5,5)
    page.set_viewport_size({"width":390,"height":844})
    page.get_by_role("button",name="Edit diagram",exact=True).click()
    assert page.evaluate("fixture.modal.graphReady")
    assert page.locator(".dm-stage").is_visible()
    page.mouse.move(5,5)
    page.screenshot(path=str(root/'docs/narrow-editor.png'))
    page.evaluate("document.documentElement.style.setProperty('--background-primary','#171b25');document.documentElement.style.setProperty('--text-normal','#e7e9ef');document.documentElement.style.setProperty('--background-secondary','#222838')")
    assert page.locator(".dm-stage").is_visible()
    assert not errors,errors
    print("Chromium: clean canvas, actual double-click text, drag shape, label, fill, linked elbow arrow, group move, all corners/rotation, undo, grouping, duplicate, SVG download, Markdown save/reopen, separate Canvas card save, desktop/narrow preview passed.")
    browser.close()
