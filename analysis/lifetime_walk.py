"""How far does one average human walk in a lifetime, and how far is that to the Moon?
Prints the headline numbers and writes data/sensitivity.csv."""
import csv, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')

STEPS_PER_DAY = 4961        # Althoff et al., Nature 2017: mean of 717,527 smartphone users, 111 countries
STRIDE_M = 0.70             # average adult step length
YEARS = 72                  # walking from the 1st birthday to 73
EARTH_KM = 40075.0          # equatorial circumference
MOON_KM = 384400.0          # mean Earth-Moon distance

def walk(steps_day=STEPS_PER_DAY, stride=STRIDE_M, years=YEARS):
    steps = steps_day * 365.25 * years
    km = steps * stride / 1000
    return steps, km, km / EARTH_KM, km / MOON_KM

def main():
    s, km, laps, moon = walk()
    print(f'steps in a lifetime : {s:,.0f}')
    print(f'distance            : {km:,.0f} km')
    print(f'around the Earth    : {laps:.2f} times')
    print(f'to the Moon         : {moon * 100:.1f} %')
    print(f'days of walking to reach the Moon at this pace: {MOON_KM * 1000 / STRIDE_M / STEPS_PER_DAY:,.0f} ({MOON_KM * 1000 / STRIDE_M / STEPS_PER_DAY / 365.25:.0f} years)')
    rows = []
    for spd in (3000, 4961, 7500, 10000, 15000):
        for stride in (0.60, 0.70, 0.80):
            s, km, laps, moon = walk(spd, stride)
            rows.append([spd, stride, round(s), round(km), round(laps, 2), round(moon * 100, 1)])
    with open(os.path.join(D, 'sensitivity.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['steps_per_day', 'stride_m', 'lifetime_steps', 'km', 'times_around_earth', 'percent_to_moon']); w.writerows(rows)
    print('\nsteps/day  stride  km         laps  % to Moon')
    for r in rows: print(f'{r[0]:9,d}  {r[1]:.2f}   {r[3]:9,d}  {r[4]:5.2f}  {r[5]:5.1f}')

if __name__ == '__main__':
    main()
