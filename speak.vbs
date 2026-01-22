Set Sapi = Wscript.CreateObject("SAPI.SpVoice")
For Each Arg In Wscript.Arguments
    Sapi.Speak Arg
Next
