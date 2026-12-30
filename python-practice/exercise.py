import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

plot = sns.displot([0, 1, 2, 3, 4, 5])

plot.savefig("plot.png")
plt.show()