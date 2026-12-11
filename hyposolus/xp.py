from hyposolus.common import *

avg_xp_per_enemy = 100
xp_per_level = []

xp_per_level.extend([(1000 + (600 * lvl)) for lvl in range(20)])
xp_per_level.extend([(1400 + (700 * lvl)) for lvl in range(20, 40)])
xp_per_level.extend([(1400 + (800 * lvl)) for lvl in range(40, 60)])
xp_per_level.extend([(1400 + (900 * lvl)) for lvl in range(60, 80)])
xp_per_level.extend([(1400 + (1000 * lvl)) for lvl in range(80, 100)])


total_xp_for_level = []
for i, xp_req in enumerate(xp_per_level):
    total_xp_for_level.append(sum(xp_per_level[:i]))


def xp_to_level(xp):
    for lvl, tot_req in enumerate(total_xp_for_level):
        if xp < tot_req:
            break

    leftover_xp = xp - total_xp_for_level[lvl-1]
    return lvl, leftover_xp




if __name__ == '__main__':
    for i, xp_req in enumerate(xp_per_level):
        print(f'lvl {i} -> {i+1}:', xp_req, 'avg. enemies to kill:', xp_req / avg_xp_per_enemy)

    print('total_xp_for_level:', total_xp_for_level)

    for xp in (0, 100, 1534, 8438, 111_111, 4_300_200):
        lvl, leftover_xp = xp_to_level(xp)
        print(f'{xp}: lvl:{lvl}, leftover xp: {leftover_xp}')


    import numpy as np
    import matplotlib.pyplot as plt

    # Levels
    levels = np.array([1, 10, 50, 100])

    # HP values
    hp = np.array([100, 200, 1000, 2500])

    # Fit an exponential or polynomial curve (polynomial degree 3)
    coeffs = np.polyfit(levels, hp, 3)
    poly = np.poly1d(coeffs)

    # Generate smooth x values for plotting
    x = np.linspace(1, 100, 2500)
    y = poly(x)

    # Plot
    plt.plot(levels, hp, 'ro', label="Data Points")  # Original points
    plt.plot(x, y, 'b-', label="Fitted Curve")  # Smooth curve
    plt.xlabel("Level")
    plt.ylabel("HP")
    plt.title("HP Growth Curve")
    plt.legend()
    plt.grid()
    plt.show()