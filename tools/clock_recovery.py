"""Exercise the installed editor with normal playback and a controlled frame-clock fault."""
from pathlib import Path
import json
import os
from playwright.sync_api import sync_playwright, expect


def exercise(engine, channel):
    page_url = Path(os.environ.get("NOSPOIL_TEST_PAGE", "build/desktop/index.html"))
    browser = engine.chromium.launch(channel=channel, headless=True, args=["--mute-audio"])
    try:
        page = browser.new_page(offline=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.add_init_script("""
            window.probe = {inject:false, stale:0, frames:0, altered:0, maxGap:0};
            const proto = HTMLVideoElement.prototype;
            const register = proto.requestVideoFrameCallback;
            proto.requestVideoFrameCallback = function(callback) {
                return register.call(this, (now, data) => {
                    if (!this.paused && !this.seeking && this.readyState >= 2) {
                        const gap = Math.abs(this.currentTime - data.mediaTime);
                        probe.maxGap = Math.max(probe.maxGap, gap);
                        probe.frames++;
                        if (probe.stale > 0) {
                            // Simulate queued callbacks delivered after a renderer stall.
                            data = {...data, mediaTime:this.currentTime - .5, expectedDisplayTime:now-500};
                            probe.stale--;
                        } else if (probe.inject) {
                            data = {...data, mediaTime: this.currentTime - 0.5};
                            probe.altered++;
                        }
                    }
                    callback(now, data);
                });
            };
        """)
        page.goto(page_url.resolve(strict=True).as_uri())
        page.set_input_files("#media", "research/lab/demo.mp4")
        status = page.locator("#status")
        captions = page.locator("#captions")
        video = page.locator("video")
        expect(status).to_have_text("Ready")
        page.set_input_files("#track", "research/lab/demo.srt")
        expect(page.locator("#trackState")).to_contain_text("4 cues")
        page.click("#edit")
        page.click("button[value=ok]")
        page.select_option("#list", "2")
        page.select_option("#word", "4")
        page.fill("#mark", "15.100")
        page.click("#approve")
        page.check("input[value=approved]")
        expect(status).to_have_text("Approved edits")
        page.click("#view")
        page.check("input[value=approved]")
        expect(status).to_have_text("Approved edits")
        report = {"browser": channel, "version": browser.version, "normal": 0}
        try:
            for attempt in range(5):
                video.evaluate("v => {v.currentTime = 14.6}")
                expect(captions).to_have_text("The only witness was")
                if attempt == 0:
                    page.evaluate("probe.stale=3")
                video.evaluate("v => v.play()")
                expect(captions).to_have_text("my sister.")
                video.evaluate("v => v.pause()")
                expect(status).to_have_text("Approved edits")
                assert page.evaluate("probe.stale===0")
                report["normal"] += 1
            video.evaluate("v => {v.currentTime = 13}")
            expect(captions).to_have_text("The only witness was")
            video.evaluate("v => {probe.inject = true; return v.play()}")
            expect(status).to_have_text("Playback clock changed · Original restored")
            expect(page.locator("input[value=original]")).to_be_checked()
            expect(captions).to_have_text("The only witness was my sister.")
            assert video.evaluate("v => v.paused")
            assert page.evaluate("probe.altered") >= 2
            report["paused_and_restored"] = True
            page.evaluate("probe.inject=false")
            page.check("input[value=approved]")
            expect(status).to_have_text("Approved edits")
            expect(captions).to_have_text("The only witness was")
            video.evaluate("v => {v.currentTime=14.6}")
            expect(video).to_have_js_property("seeking", False)
            video.evaluate("v => v.play()")
            expect(captions).to_have_text("my sister.")
            video.evaluate("v => v.pause()")
            assert not errors, errors
            report["resumed"] = True
        finally:
            report.update(probe=page.evaluate("probe"), status=status.inner_text(), errors=errors)
            print(json.dumps(report), flush=True)
    finally:
        browser.close()


if __name__ == "__main__":
    with sync_playwright() as engine:
        import sys
        for channel in sys.argv[1:] or ("msedge", "chrome"):
            exercise(engine, channel)
