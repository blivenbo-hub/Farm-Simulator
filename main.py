import inspect
import flet as ft
import farm_backend as fb


def main(page: ft.Page):
    page.title = "Farm, Bakery & Fishing Simulator"
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 12
    page.theme_mode = ft.ThemeMode.LIGHT

    ui_state = {
        "tab": "farm",
        "location": "small pond",
        "bait": "auto",
        "logs": [],
    }

    log_column = ft.Column(spacing=2)
    content_area = ft.Column(spacing=12, expand=True)

    def notify(msg: str, kind: str = "info"):
        colors = {
            "positive": ft.Colors.GREEN_800,
            "warning": ft.Colors.ORANGE_800,
            "negative": ft.Colors.RED_800,
            "info": ft.Colors.BLUE_GREY_800,
        }
        ui_state["logs"].insert(0, msg)
        ui_state["logs"] = ui_state["logs"][:15]
        log_column.controls = [
            ft.Text(line, size=12, color=ft.Colors.GREY_800)
            for line in ui_state["logs"]
        ]

        snack = ft.SnackBar(
            content=ft.Text(msg, color=ft.Colors.WHITE),
            bgcolor=colors.get(kind, ft.Colors.BLUE_GREY_800),
            duration=2000,
        )
        if hasattr(page, "show_dialog"):
            page.show_dialog(snack)
        else:
            page.overlay.append(snack)
            snack.open = True

    game_ready = False

    def refresh_all():
        if not game_ready:
            return
        build_view()
        page.update()


    async def trigger(fn, *args):
        result = fn(*args)
        if inspect.isawaitable(result):
            await result

    def action_btn(label: str, fn, *args, bgcolor=None):
        return ft.Button(
            label,
            bgcolor=bgcolor,
            color=ft.Colors.WHITE if bgcolor else None,
            on_click=lambda e, f=fn, a=args: page.run_task(trigger, f, *a),
        )

    def card(title: str, controls: list):
        return ft.Container(
            padding=12,
            border_radius=10,
            border=ft.Border.all(1, ft.Colors.GREY_300),
            bgcolor=ft.Colors.WHITE,
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Text(title, weight=ft.FontWeight.BOLD, size=16),
                    *controls,
                ],
            ),
        )

    def switch_tab(tab_name: str):
        ui_state["tab"] = tab_name
        refresh_all()

    # ============================================================
    # FARM & BAKERY VIEW
    # ============================================================
    def build_farm_view():
        inv_items = [
            f"Wheat: {game.w}/{fb.MAX_WHEAT}",
            f"Flour: {game.f}/{fb.MAX_FLOUR}",
            f"Bread: {game.b}/{fb.MAX_BREAD}",
        ]
        if game.lvl >= 2:
            inv_items += [
                f"Eggs: {game.eg}/{fb.MAX_EGG}",
                f"Sugar: {game.su}/{fb.MAX_SUGAR}",
                f"Cream: {game.cre}/{fb.MAX_CREAM}",
                f"Whipped Cream: {game.wc}/{fb.MAX_WHIPPED_CREAM}",
                f"Cake: {game.ca}/{fb.MAX_CAKE}",
            ]
        if game.lvl >= 3:
            inv_items.append(f"Coops: {game.coop}")
        if game.lvl >= 5:
            inv_items.append(f"Cow Sheds: {game.barn}")
        if game.lvl >= 9:
            inv_items += [
                f"Corn: {game.corn}/{fb.MAX_CORN}",
                f"Corn Bread: {game.corn_b}/{fb.MAX_CORN_BREAD}",
            ]
        if game.lvl >= 10:
            inv_items.append(f"Gems: {game.gem}/{fb.MAX_GEM}")

        stats_card = card(
            f"Farm Level {game.lvl}  |  Active Tasks: {game.active_tasks}",
            [
                ft.Text(
                    f"Gold: {game.g} / {fb.WIN_GOLD * game.lvl}   •   "
                    f"XP: {game.xp} / {500 * game.lvl}",
                    weight=ft.FontWeight.W_600,
                    color=ft.Colors.AMBER_900,
                ),
                ft.Divider(height=1),
                ft.Text("  |  ".join(inv_items), size=13),
            ],
        )

        # Farm & Animals buttons
        farm_btns = [
            action_btn("Plant Wheat (1g)", game.wheat),
            action_btn("Mill Flour (1w, 4g)", game.flour),
        ]
        if game.lvl >= 3:
            lbl = "Buy Coop (200g)" if game.coop == 0 else "Collect Eggs (10g)"
            farm_btns.append(action_btn(lbl, game.f_egg))
        if game.lvl >= 5:
            lbl = "Buy Cow Shed (250g)" if game.barn == 0 else "Collect Cream (15g)"
            farm_btns.append(action_btn(lbl, game.f_cream))
        if game.lvl >= 9:
            farm_btns.append(action_btn("Plant Corn (25g)", game.plant_corn))
        if game.lvl >= 10:
            farm_btns.append(action_btn("Mine Gems (5g)", game.mine))

        # Bakery buttons
        bakery_btns = [action_btn("Bake Bread", game.bread)]
        if game.lvl >= 2:
            bakery_btns.append(action_btn("Make Whipped Cream", game.whipped_cream))
            bakery_btns.append(action_btn("Bake Cake", game.cake))
        if game.lvl >= 9:
            bakery_btns.append(action_btn("Bake Corn Bread", game.corn_bread))

        # Sell buttons
        sell_btns = [action_btn("Sell Bread (+20g)", game.sell_bread, bgcolor=ft.Colors.AMBER_700)]
        if game.lvl >= 2:
            sell_btns.append(action_btn("Sell Cake (+150g)", game.sell_cake, bgcolor=ft.Colors.AMBER_700))
        if game.lvl >= 9:
            sell_btns.append(action_btn("Sell Corn Bread (+220g)", game.sell_corn_b, bgcolor=ft.Colors.AMBER_700))
        if game.lvl >= 10:
            sell_btns.append(action_btn("Sell Gem (+500g)", game.sell_gem, bgcolor=ft.Colors.AMBER_700))

        # Shop & Upgrades
        shop_btns = []
        if game.lvl >= 2:
            shop_btns += [
                action_btn("Buy Egg (20g)", game.buy_egg, bgcolor=ft.Colors.TEAL_700),
                action_btn("Buy Cream (30g)", game.buy_cream, bgcolor=ft.Colors.TEAL_700),
                action_btn("Buy Sugar (10g)", game.buy_sugar, bgcolor=ft.Colors.TEAL_700),
            ]
        if game.lvl >= 4:
            f_cost = 500 + game.f_upgrade * 500
            shop_btns.append(
                action_btn(f"Upgrade Farm Lv.{game.f_upgrade + 1} ({f_cost}g)", game.upgrade_farm, bgcolor=ft.Colors.PURPLE_700)
            )
        if game.lvl >= 5:
            b_cost = 500 + game.b_upgrade * 500
            shop_btns.append(
                action_btn(f"Upgrade Bakery Lv.{game.b_upgrade + 1} ({b_cost}g)", game.upgrade_bakery, bgcolor=ft.Colors.PURPLE_700)
            )
        if not shop_btns:
            shop_btns.append(ft.Text("Shop unlocks at Farm Level 2.", italic=True))

        return [
            stats_card,
            card("Farm & Animals", [ft.Row(farm_btns, wrap=True, spacing=8)]),
            card("Bakery", [ft.Row(bakery_btns, wrap=True, spacing=8)]),
            card("Sell Goods", [ft.Row(sell_btns, wrap=True, spacing=8)]),
            card("Shop & Upgrades", [ft.Row(shop_btns, wrap=True, spacing=8)]),
        ]

    # ============================================================
    # FISHING VIEW (UNLOCKS AT FARM LEVEL 10)
    # ============================================================
    def build_fishing_view():
        if game.lvl < 10:
            return [
                card(
                    "Fishing Adventure Locked",
                    [
                        ft.Text(
                            f"Reach Farm Level 10 to unlock the lake & tackle shop "
                            f"(Current Farm Level: {game.lvl})."
                        )
                    ],
                )
            ]

        fish_stats = card(
            f"Fishing Level {game.f_lvl}  |  Active Tasks: {game.active_tasks}",
            [
                ft.Text(
                    f"Cash: ${game.cash} / ${500 * game.f_lvl}   •   "
                    f"Fishing XP: {game.f_xp} / {500 * game.f_lvl}",
                    weight=ft.FontWeight.W_600,
                    color=ft.Colors.GREEN_800,
                ),
                ft.Divider(height=1),
                ft.Text(
                    f"Depth: {game.depth} | Accuracy: {game.accuracy} | "
                    f"Strength: {game.strength} | Skill: {game.skill}",
                    size=13,
                ),
                ft.Text(
                    f"Rod: {(game.rod or 'None').title()} | Line: {game.line.title()} | "
                    f"Boat: {(game.boat or 'None').title()} | Caught: {game.total_caught}",
                    size=13,
                ),
            ],
        )

        # Location & Bait Dropdowns
        avail_locs = game.available_locations()
        if ui_state["location"] not in avail_locs:
            ui_state["location"] = avail_locs[0]

        loc_dd = ft.Dropdown(
            label="Location",
            value=ui_state["location"],
            width=180,
            options=[ft.dropdown.Option(key=loc, text=loc.title()) for loc in avail_locs],
        )

        bait_opts = [ft.dropdown.Option(key="auto", text="Auto Bait")]
        valid_bait_keys = {"auto"}
        for b_name, qty in game.bait.items():
            if qty > 0:
                valid_bait_keys.add(b_name)
                bait_opts.append(ft.dropdown.Option(key=b_name, text=f"{b_name.title()} ({qty})"))
        if ui_state["bait"] not in valid_bait_keys:
            ui_state["bait"] = "auto"

        bait_dd = ft.Dropdown(
            label="Bait",
            value=ui_state["bait"],
            width=190,
            options=bait_opts,
        )

        def on_cast(e):
            ui_state["location"] = loc_dd.value or "small pond"
            ui_state["bait"] = bait_dd.value or "auto"
            page.run_task(trigger, game.fish_at, ui_state["location"], ui_state["bait"])

        owned_bait = [f"{k.title()}: {v}" for k, v in game.bait.items() if v > 0]
        dock_card = card(
            "Dock & Bait Gathering",
            [
                ft.Row([loc_dd, bait_dd], wrap=True, spacing=8),
                ft.Row(
                    [
                        ft.Button("Cast Line (3.0s)", bgcolor=ft.Colors.BLUE_700, color=ft.Colors.WHITE, on_click=on_cast),
                        action_btn("Gather Worms (2.0s)", game.gather_bait, "worms", bgcolor=ft.Colors.BROWN_600),
                        action_btn("Gather Insects (2.0s)", game.gather_bait, "insects", bgcolor=ft.Colors.BROWN_600),
                    ],
                    wrap=True,
                    spacing=8,
                ),
                ft.Text(
                    f"Bait Box ({game.bait_used()}/{game.bait_capacity}): "
                    + (", ".join(owned_bait) if owned_bait else "Empty"),
                    size=12,
                ),
            ],
        )

        # Live Fish Tanks & Market
        tank_summary = "  |  ".join(
            f"{fam.title()}: {game.fish_used(fam)}/{cap}"
            for fam, cap in game.fish_capacity.items()
        )
        total_val = sum(fb.FISH[n]["value"] * q for n, q in game.fish.items())

        sell_fish_btns = [
            action_btn(f"Sell All Fish (+${total_val})", game.sell_all_fish, bgcolor=ft.Colors.AMBER_700),
            action_btn("100g → $100", game.exchange_gold_to_cash, 100, bgcolor=ft.Colors.GREEN_700),
            action_btn("$100 → 100g", game.exchange_cash_to_gold, 100, bgcolor=ft.Colors.GREEN_700),
        ]
        for name, qty in game.fish.items():
            if qty > 0:
                val = fb.FISH[name]["value"]
                sell_fish_btns.append(
                    action_btn(f"Sell 1 {name.title()} (${val}) [{qty}]", game.sell_individual_fish, name, 1)
                )

        market_card = card(
            "Live Tanks & Fish Market",
            [
                ft.Text(tank_summary, size=13),
                ft.Row(sell_fish_btns, wrap=True, spacing=8),
            ],
        )

        # Tackle, Boats & Licenses
        gear_btns = []
        for name, info in fb.RODS.items():
            if game.f_lvl >= info["level"]:
                lbl = f"{name.title()} (Owned)" if game.rod == name else f"{name.title()} (${info['price']})"
                gear_btns.append(action_btn(lbl, game.buy_rod, name))

        for name, info in fb.LINES.items():
            if game.f_lvl >= info["level"] and info["price"] > 0:
                lbl = f"{name.title()} Line (Owned)" if game.line == name else f"{name.title()} Line (${info['price']})"
                gear_btns.append(action_btn(lbl, game.buy_line, name))

        for name, info in fb.BOATS.items():
            if game.f_lvl >= info["level"]:
                lbl = f"{name.title()} (Owned)" if game.boat == name else f"{name.title()} (${info['price']})"
                gear_btns.append(action_btn(lbl, game.buy_boat, name))

        for loc, req in fb.LOCATION_REQUIREMENTS.items():
            if game.f_lvl >= req["level"] and loc not in game.licenses:
                gear_btns.append(
                    action_btn(f"{loc.title()} License (${req['price']})", game.buy_license, loc, bgcolor=ft.Colors.TEAL_700)
                )

        up_cost = 200 + game.storage_upgrades * 200
        gear_btns.append(
            action_btn(f"Upgrade Tanks/Box (${up_cost})", game.buy_fishing_storage, bgcolor=ft.Colors.PURPLE_700)
        )

        tackle_card = card(
            "Tackle, Boats & Licenses",
            [ft.Row(gear_btns, wrap=True, spacing=8)],
        )

        # Bait Shop
        bait_shop_btns = [
            action_btn(f"Buy {name.title()} (${price})", game.buy_fishing_bait, name, 1, bgcolor=ft.Colors.TEAL_700)
            for name, price in fb.BAIT_BUY_PRICES.items()
        ]
        for name, qty in game.bait.items():
            if qty > 0:
                sp = fb.BAIT_SELL_PRICES[name]
                bait_shop_btns.append(
                    action_btn(f"Sell 1 {name.title()} (+${sp})", game.sell_fishing_bait, name, 1, bgcolor=ft.Colors.AMBER_700)
                )

        bait_card = card("Bait Shop", [ft.Row(bait_shop_btns, wrap=True, spacing=8)])

        return [fish_stats, dock_card, market_card, tackle_card, bait_card]

    # ============================================================
    # MAIN LAYOUT
    # ============================================================
    def build_view():
        top_bar = ft.Container(
            padding=10,
            border_radius=10,
            bgcolor=ft.Colors.GREEN_800,
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Text("Farm, Bakery & Fishing", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    ft.Row(
                        wrap=True,
                        spacing=6,
                        controls=[
                            ft.Button("Save", on_click=lambda e: game.save_game()),
                            ft.Button("Load", on_click=lambda e: game.load_game()),
                            ft.Button("New", on_click=lambda e: game.reset()),
                            ft.Button(
                                "Farm & Bakery",
                                bgcolor=ft.Colors.AMBER_700 if ui_state["tab"] == "farm" else None,
                                color=ft.Colors.WHITE if ui_state["tab"] == "farm" else None,
                                on_click=lambda e: switch_tab("farm"),
                            ),
                            ft.Button(
                                "Fishing (Lv. 10)",
                                bgcolor=ft.Colors.BLUE_700 if ui_state["tab"] == "fish" else None,
                                color=ft.Colors.WHITE if ui_state["tab"] == "fish" else None,
                                on_click=lambda e: switch_tab("fish"),
                            ),
                        ],
                    ),
                ],
            ),
        )

        body = build_farm_view() if ui_state["tab"] == "farm" else build_fishing_view()
        log_card = card("Activity Log", [log_column])

        content_area.controls = [top_bar, *body, log_card]

    game = fb.FarmGame(on_update=refresh_all, on_notify=notify)
    game_ready = True

    if game.has_save():
        game.load_game()
    else:
        build_view()

    page.add(ft.SafeArea(content=content_area))


if __name__ == "__main__":
    if hasattr(ft, "run"):
        ft.run(main)
    else:
        ft.app(main)

