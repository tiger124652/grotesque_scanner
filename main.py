import tkinter as tk
import asyncio
from async_tkinter_loop import async_handler, async_mainloop
from mcstatus import JavaServer


async def scan(ip):
    try:
        server = await JavaServer.async_lookup(ip, timeout=10)
        status = await server.async_status()
        servers[ip] = status
        servers_list.insert(tk.END, ip)
    except (TimeoutError ,ConnectionRefusedError, OSError):
        pass


@async_handler
async def scanning():
    button_scan.config(state="disable")

    servers.clear()
    servers_list.delete(0, tk.END)

    SIZE_LIST_IPS = int(chunk_port.get())
    MAX_PORTS = int(to_port.get())
    MIN_PORTS = int(from_port.get())
    IP = entry_ip.get()

    ips_m = [[IP + ":" + str(i) for i in range(((n - 1) * SIZE_LIST_IPS) + 1, n * SIZE_LIST_IPS + 1)] for n in
         range((MIN_PORTS // SIZE_LIST_IPS)+1, MAX_PORTS // SIZE_LIST_IPS + 1)]
    for ips in ips_m:
        print(ips[0] + "-" + ips[-1])
        tasks = []
        for ip in ips:
            tasks.append(asyncio.create_task(scan(ip)))
            pass
        for task in tasks:
            await task

    button_scan.config(state="normal")


@async_handler
async def selection_changed(event):
    selection = event.widget.curselection()
    if selection:
        index = selection[0]
        status = servers[event.widget.get(index)]

        server_mods.config(text="MODS: "+str("modinfo" in status.raw and not status.forge_data is None))

        server_ip.config(text="IP: "+event.widget.get(index))
        if type(status.motd.raw) == dict:
            server_name.config(text="Название с блатным цветом")
        else:
            server_name.config(text=status.motd.raw)
        server_version.config(text="VERSION: "+status.version.name)

        players = []
        if status.players.sample:
            players = [pl.name for pl in status.players.sample]
        server_players.config(text=' '.join(players) + " ("+str(status.players.online)+")")

        #if not status.icon is None:
        #    icon = tk.PhotoImage(data=status.icon)
        #    image_server.config(image=icon)
        #else:
        #    image_server.config(image=image_steeve)


servers = {}

root = tk.Tk()
root.title("Grotesque scanner")
root.iconbitmap("sticker.ico")

root.rowconfigure(0, weight=1)
root.rowconfigure(1, weight=1)
root.rowconfigure(2, weight=1)
root.rowconfigure(3, weight=1)
root.rowconfigure(4, weight=1)
root.rowconfigure(5, weight=1)
root.rowconfigure(6, weight=1)
root.rowconfigure(7, weight=1)
root.rowconfigure(8, weight=1)
root.columnconfigure(0, weight=1)
root.columnconfigure(1, weight=1)
root.columnconfigure(2, weight=1)
root.columnconfigure(3, weight=1)
root.columnconfigure(4, weight=1)

scroll_bar = tk.Scrollbar(root)
scroll_bar.grid(row=0, column=0, sticky="nsew", rowspan=9)

servers_list = tk.Listbox(root)
servers_list.bind("<<ListboxSelect>>", selection_changed)
scroll_bar.config(command=servers_list.yview)
servers_list.grid(row=0, column=1, sticky="nsew", rowspan=9)

image_steeve = tk.PhotoImage(file="steeve.png")
image_server = tk.Label(root, image=image_steeve, background="black")
image_server.grid(row=0, column=2, sticky="snew", columnspan=3)

server_name = tk.Label(root, text="Server name", font=("Arial", 14))
server_name.grid(row=1, column=2, sticky="w", columnspan=3)

server_ip = tk.Label(root, text="IP: 1488:1488", font=("Arial", 14))
server_ip.grid(row=2, column=2, sticky="w", columnspan=3)

server_version = tk.Label(root, text="VERSION: 1488", font=("Arial", 14))
server_version.grid(row=3, column=2, sticky="w", columnspan=3)

server_players = tk.Label(root, text="PLAYERS: GrotesqueSteve (1)", font=("Arial", 14))
server_players.grid(row=4, column=2, sticky="w", columnspan=3)

server_mods = tk.Label(root, text="MODS: False", font=("Arial", 14))
server_mods.grid(row=5, column=2, sticky="w", columnspan=3)

from_port = tk.Spinbox(root)
from_port.grid(row=6, column=2, sticky="snew")
to_port = tk.Spinbox(root)
to_port.grid(row=6, column=3, sticky="snew")
chunk_port = tk.Spinbox(root)
chunk_port.grid(row=6, column=4, sticky="snew")

entry_ip = tk.Entry(root)
entry_ip.grid(row=7, column=2, columnspan=3, sticky="snwe")

button_scan = tk.Button(root, text="SCAN!!!", background="red", command=scanning)
button_scan.grid(row=8, column=2, sticky="snew", columnspan=3)

async_mainloop(root)