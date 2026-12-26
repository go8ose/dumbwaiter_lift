from dumb_waiter.io import Input,Output




def find_chip():
    return 0

class OutPin(Output):
    def __init__(self, *args, **kwargs):
        self.state = 0
        pass

    @property
    def value(self):
        return self.state

    def on(self):
        self.state = 1

    def off(self):
        self.state = 0

class InPin(Input):
    def __init__(self, *args, **kwargs):
       self.var = False
       self.falling_edge_callback = None
       self.rising_edge_callback = None

    def __call__(self):
        return self.var

    
    # I need a wait to change the fake input, hence below methods.
    def toggle(self):
        old_var = self.var
        self.var = not self.var
        if self.falling_edge_callback is not None:
            if old_var == True:
                self.falling_edge_callback()
        if self.rising_edge_callback is not None:
            if old_var == False:
                self.rising_edge_callback()

    def on(self):
        if self.var == True:
            return
        self.var = True
        if self.rising_edge_callback is not None:
            self.rising_edge_callback()

    def off(self):
        if self.var == False:
            return
        self.var = False
        if self.falling_edge_callback is not None:
            self.falling_edge_callback()

