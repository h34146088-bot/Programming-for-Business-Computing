menu = {
    "酸辣湯" : 35,
    "蛋花湯" : 30,
    "魚丸湯" : 30,
    "貢丸湯" : 30,
    "魚皮湯" : 40,
}
order = {
    'A' : ["酸辣湯"],
    'B' : ["魚丸湯"],
    'C' : ["貢丸湯"],
    'D' : ["魚皮湯"]
}
order['B'] = ["魚皮湯"]
order['F'] = ["蛋花湯"]
order['A'].append("貢丸湯")
print("A最後的訂單內容為: ", order['A'])
total = menu[order['A'][0]] + menu[order['A'][1]] + menu[order['B'][0]] + menu[order['C'][0]] +menu[order['D'][0]] + menu[order['F'][0]]
print("menu:",menu)
print("order:",order)
print("總金額為:",total)