-- Opt-in local sidecar only. Never disable native rendering.
local utils = require "mp.utils"
local active
local function detach()
    if not active then return end
    local old=active
    active=nil
    if mp.get_property("path")~=old.path then return end
    local tracks=mp.get_property_native("track-list",{})
    for _,t in ipairs(tracks) do
        if t.type=="sub" and t.id==old.id and t["external-filename"]==old.file then
            if mp.get_property_number("sid")==old.id then
                mp.set_property("sid",old.previous)
            end
            mp.commandv("sub-remove",old.id)
            break
        end
    end
end
local function attach()
    if active then return end
    local path=mp.get_property("path")
    if not path or path:find("://",1,true) then return end
    local file=path:gsub("%.[^./\\]+$","")..".nospoil.en.srt"
    local info=utils.file_info(file)
    if not info or not info.is_file or info.size>8388608 then return end
    local known={}
    for _,t in ipairs(mp.get_property_native("track-list",{})) do
        if t.type=="sub" then
            if t["external-filename"]==file then return end
            known[t.id]=true
        end
    end
    local prev=mp.get_property("sid","no")
    mp.commandv("sub-add",file,"auto","NoSpoil","en")
    for _,t in ipairs(mp.get_property_native("track-list",{})) do
        if t.type=="sub" and not known[t.id] and t["external-filename"] then
            active={id=t.id,path=path,previous=prev,file=t["external-filename"]}
            mp.set_property_number("sid",t.id)
            return
        end
    end
end
mp.register_script_message("attach",attach)
mp.register_script_message("detach",detach)
mp.add_key_binding(nil,"toggle",function() if active then detach() else attach() end end)
mp.register_event("end-file",function() active=nil end)
mp.register_event("shutdown",detach)
