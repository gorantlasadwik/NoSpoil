-- Lab extension for VLC 3.0.24. Do not install for unattended replacement.
local dialog, label, previous, uri, added, input
function descriptor()
    return {title="NoSpoil (lab)",version="0.2",author="NoSpoil contributors",
            capabilities={"input-listener"},description="Explicit local sidecar trial"}
end
function input_changed()
    previous,uri,added,input=nil,nil,nil,nil
    if label then label:set_text("Use VLC's Subtitle menu to check the current track.") end
end
-- Metadata notifications also arrive during sidecar discovery.
function meta_changed()
    if uri and vlc.input.item() and vlc.input.item():uri()~=uri then input_changed() end
end
function attach()
    if previous~=nil then
        label:set_text("Sidecar loaded. Select it via Subtitle, then confirm.")
        return
    end
    local item=vlc.input.item()
    if not item then return end
    local location=item:uri()
    if not location:match("^file:///") then label:set_text("Local files only.") return end
    local path=vlc.strings.decode_uri(location:sub(8))
    if path:match("^/%a:/") then path=path:sub(2) end
    if path:match("^//") or path:find("\\",1,true) then return end
    local file,n=path:gsub("%.[^./]+$",".nospoil.en.srt")
    if n~=1 then return end
    local f=io.open(file,"rb")
    if not f then label:set_text("No English sidecar found.") return end
    local size=f:seek("end")
    f:close()
    if not size or size>8388608 then return end
    input=vlc.object.input()
    previous=vlc.var.get(input,"spu-es")
    if not previous or previous<0 then label:set_text("Select the source subtitle first.") previous=nil return end
    uri=location
    vlc.input.add_subtitle(file)
    label:set_text("Choose the sidecar via Subtitle, then confirm the selection.")
end
function confirm()
    if not uri or not vlc.input.item() or vlc.input.item():uri()~=uri then return end
    local now=vlc.var.get(input,"spu-es")
    if now and now>=0 and now~=previous then
        added=now
        label:set_text("Track recorded. Return to source is available.")
    else
        label:set_text("Choose the new track in Subtitle before confirming.")
    end
end
function restore()
    if added and input and vlc.input.item() and vlc.input.item():uri()==uri and vlc.var.get(input,"spu-es")==added then
        vlc.var.set(input,"spu-es",previous)
        vlc.var.set(input,"time",vlc.var.get(input,"time"))
    end
    input_changed()
end
function activate()
    dialog=vlc.dialog("NoSpoil lab")
    label=dialog:add_label("Test only. VLC's Subtitle menu remains available.",1,1,3,1)
    dialog:add_button("Load sidecar",attach,1,2,1,1)
    dialog:add_button("Confirm new track",confirm,2,2,1,1)
    dialog:add_button("Return to source",restore,3,2,1,1)
    dialog:show()
end
function deactivate() restore() if dialog then dialog:delete() end label=nil dialog=nil end
function close() vlc.deactivate() end
