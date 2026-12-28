import disnake
from disnake.ext import commands

import secrets
import re

class OTHER(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.dice_bag: dict[int, list[int]] = {}

    @commands.command(name="dice", aliases=["d", "кубик", "куб"])
    async def dice(self, ctx: commands.Context):
        userEnter = ctx.message.content.strip().split()[1:]

        embed = disnake.Embed()
        min_drop = 0
        max_drop = 0
        summ_drop = 0

        if userEnter:
            result_text = ""

            for dice in userEnter:
                try:
                    count, value = dice.split("d")
                    count = int(count)

                    if any(op in value for op in "+*-"): 
                        sides, modf, value_modf = re.split(r"([+*\-])", value)
                        sides = int(sides)
                        value_modf = int(value_modf)
                    else: 
                        sides = int(value)
                        modf = False
                        value_modf = False

                    if count < 1 or sides <= 1: 
                        result_text += f"**`[{dice}]`** – `Неверный ввод`\n"
                        continue
                    if count > 100 or sides > 2000:
                        result_text += f"**`[{dice}]`** – Ограничение: Сторон `[2<N<2.000]`, количество бросков `[1<N<100]`\n"
                        continue

                    min_drop += count  
                    max_drop += count * sides
                    generate_result = ""

                    for _ in range(count):
                        secure_rng = secrets.SystemRandom()
                        
                        if sides not in list(self.dice_bag.keys()):
                            self.dice_bag[sides] = secure_rng.sample(range(1, sides + 1), sides)

                        if len(self.dice_bag[sides]) <= sides // 2:
                            self.dice_bag[sides] = secure_rng.sample(range(1, sides + 1), sides)

                        if modf:
                            if modf == "+": generate_result += f"`{self.dice_bag[sides][0] + value_modf}` "
                            if modf == "-": generate_result += f"`{self.dice_bag[sides][0] - value_modf}` "
                            if modf == "*": generate_result += f"`{self.dice_bag[sides][0] * value_modf}` "
                        else:
                            generate_result += f"`{self.dice_bag[sides][0]}` "

                        summ_drop += self.dice_bag[sides].pop(0)

                    result_text += f"**`[{dice}]`** => **{generate_result}**\n"

                except:
                    result_text += f"**`[{dice}]`** – `Неверный ввод`\n"

            embed.description = result_text
            if max_drop != 0 or min_drop != 0: 
                temperature = (summ_drop - min_drop) / (max_drop - min_drop)
                temperature = max(0.0, min(1.0, temperature))
        
                embed.colour = disnake.Colour.from_rgb(
                    round(255 * min(1, 2 - 2*temperature)),
                    round(255 * min(1, 2*temperature)),
                    0
                    )
        else:
            # embed.description = "Стандартный ввод `[!dice 1d20]` (1d20 = Бросить 1 кубик с сторонами 1-20)\nКоличество бросков, или количество сторон не ограничено (`[!dice 2d23]`). (Также можно бросить несколько разных кубов `[!dice 1d20 4d6]`)"
            embed.description = "Для дополнительной информации `[!dice ?]`"
            embed.colour = disnake.Colour.from_rgb(0, 0, 80)

        await ctx.send(embed=embed)

#! LOADED FUNCTIONS
def setup(bot):
    bot.add_cog(OTHER(bot))