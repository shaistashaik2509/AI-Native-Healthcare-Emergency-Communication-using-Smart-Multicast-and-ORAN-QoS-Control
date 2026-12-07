import matplotlib.pyplot as plt

# Number of users (discrete)
users = [1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
R = 5

# 1. Initialize empty lists to store results
unicast_efficiency = []
multicast_efficiency = []

for u in users:
    m = 5 * u
    # 2. Append values to the lists instead of overwriting them
    unicast_efficiency.append(5 / m)
    multicast_efficiency.append(5 /u) # Multicast: efficiency = R / R = 1

# 3. Plotting (Now both lists have 5 elements, matching 'users')
plt.figure()
plt.plot(users, unicast_efficiency, marker='o', label='Unicast')
plt.plot(users, multicast_efficiency, marker='s', label='Multicast')

plt.xticks(users)
plt.xlabel('Number of Users (Transmitters)')
plt.ylabel('Spectral Efficiency (Normalized)')
plt.title('Spectral Efficiency vs Number of Users (5 Fixed Receivers)')
plt.legend()
plt.grid(True)
plt.show()
