No reply: the host name is wrong or there's no internet. This raises an exception, and your except block handles it.
A reply with a bad status: the server answered but refused. There's no exception, so your status_code check handles it.

