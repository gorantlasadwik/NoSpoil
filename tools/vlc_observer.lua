-- Test-only interface in a disposable VLC session. Observe the selected subtitle ID.
for i=1,180 do
    local input=vlc.object.input()
    if input then
        local f=assert(io.open("/tmp/current","a"))
        f:write(tostring(vlc.var.get(input,"spu-es")).." "..tostring(vlc.var.get(input,"time")).."\n")
        f:close()
    end
    vlc.misc.mwait(vlc.misc.mdate()+200000)
end