local phase,source,added=0,nil,nil
local function send(cmd) mp.commandv("script-message-to","nospoil",cmd) end
local function sid() return mp.get_property_number("sid",-1) end
local function check(ok,msg)
    print("NSCHECK",phase,msg,ok and "PASS" or "FAIL",sid(),mp.get_property("time-pos"))
    if not ok then mp.commandv("quit",1) end
end
mp.add_timeout(20,function() print("NSCHECK timeout FAIL");mp.commandv("quit",1) end)
mp.register_event("file-loaded",function()
    mp.set_property_bool("pause",true)
    if phase==5 then
        check(sid()~=added,"next episode")
        mp.add_timeout(.3,function() mp.commandv("quit",0) end)
        return
    end
    source=sid()
    check(source>0,"source")
    send("attach");send("attach")
    local timer
    timer=mp.add_periodic_timer(.65,function()
        phase=phase+1
        if phase==1 then
            added=sid();check(added>0 and added~=source,"activate")
            mp.commandv("seek","15.4","absolute+exact")
        elseif phase==2 then
            check(mp.get_property("sub-text",""):match("my sister")~=nil,"answer")
            mp.set_property_number("speed",1.25);mp.commandv("seek","13","absolute+exact")
        elseif phase==3 then
            check(mp.get_property("sub-text",""):match("sister")==nil and mp.get_property("sub-text",""):match("witness")~=nil,"backward")
            send("detach");send("detach")
        elseif phase==4 then
            check(sid()==source and mp.get_property("sub-text",""):match("my sister")~=nil,"restore")
            send("attach")
        else
            check(sid()~=source,"repeat")
            timer:kill();mp.commandv("playlist-next","force")
        end
    end)
end)
