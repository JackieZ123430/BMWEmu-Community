"""Trip measurements of the simulated vehicle, independent of display FPS."""
class Journey:
    def __init__(self, v):
        self.cm = self.odo_fraction = self.trip_fraction = 0.
        self.seed(v, {'trip_km':v['trip_km']})

    def seed(self, v, edit):
        # Restart only the measurement edited. Do not fold rounded display
        # values back into a running average at the next refresh.
        if 'odometer' in edit:
            self.odo_fraction = 0.
        if 'trip_km' in edit:
            self.trip_fraction = self.used = 0.
        if 'trip_km' in edit or 'avg_speed' in edit:
            km = v['trip_km'] + self.trip_fraction
            self.km = km if v['avg_speed'] else 0.
            self.hours = self.km / v['avg_speed'] if self.km else 0.
            self.speed_start = self.km
        if 'trip_km' in edit or 'average' in edit:
            self.base = v['trip_km'] + self.trip_fraction
            self.initial = self.base * v['average']
            self.fuel_km = self.weighted = 0.

    def sample(self, v, dt):
        loss = v.get('loss', ())
        active = (v['terminal'] >= 69 and 'terminal' not in loss and
                  'distance' not in loss and 'speed' not in loss)
        speed = v['speed'] if active else 0.
        valid = active and 'fuel' not in loss and 'water' not in loss
        rate = v['consumption'] if valid and speed else 0.
        auto = v['trip_auto']
        v['instant_l100'] = rate if auto else v['consumption']
        v['fuel_used_l'] = round(self.used, 4)
        if not active or dt <= 0 or dt > .75:
            return False
        hours = dt / 3600.
        km = hours * speed
        self.cm = (self.cm + km*100000) % 65536
        if not auto:
            return False
        self.hours += hours
        self.km += km
        if self.km-self.speed_start >= .01-1e-9:
            v['avg_speed'] = min(330., round(self.km / self.hours, 1))
        if not speed:
            return False
        if valid:
            self.weighted += rate*km
            self.fuel_km += km
            self.used += rate*km/100.
            v['fuel_used_l'] = round(self.used, 4)
            # XM updates average consumption after ten measured metres.
            if self.fuel_km >= .01-1e-9:
                per100 = (self.initial+self.weighted)/(self.base+self.fuel_km)
                v['average'] = min(99.9, int(per100*10+.500000001)/10.)
        self.trip_fraction += km
        self.odo_fraction += km
        steps = int((self.trip_fraction+1e-10)*10)
        if steps:
            v['trip_km'] = min(999999.9, round(v['trip_km']+steps/10, 1))
            self.trip_fraction = max(0., self.trip_fraction-steps/10)
        inc = int(self.odo_fraction+1e-10)
        if inc:
            self.odo_fraction = max(0., self.odo_fraction-inc)
            last = v['odometer']
            v['odometer'] = min(999999, last+inc)
            return v['odometer'] != last
        return False
