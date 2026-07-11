class MockMenuItem:
    def __init__(self, text, action, **kwargs):
        self.text = text
        self.action = action

class MockMenu:
    def __init__(self, *items):
        self.items = list(items)

class MockIcon:
    def __init__(self, name, image, title=None, menu=None, **kwargs):
        self.name = name
        self.image = image
        self.title = title
        self.menu = menu
        self.running = False

    def run(self):
        self.running = True

    def stop(self):
        self.running = False

    # Test helper
    def click_menu_item(self, label):
        if self.menu:
            for item in self.menu.items:
                if item.text == label:
                    # In pystray, MenuItem callbacks receive (icon, item)
                    item.action(self, item)
                    return True
        return False

MenuItem = MockMenuItem
Menu = MockMenu
Icon = MockIcon
