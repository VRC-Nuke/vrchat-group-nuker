# VRChat Group Nuker (Open Source)
Mass Kick Application For Group Shut Down, vrchat wont let group owners delete groups until the group is empty. This application automates the process for the group owner.

# How to use
install the vrchat api library with pip, `pip install vrchatapi`

NOTE: The administrator/mod must be able to kick/ban members.

1. Go to the VRChat website and copy the group ID into the python script under the config section.
2. Change `DRY_RUN = True` to  `DRY_RUN = False ` to arm the script to actually kick people, and save the file.
3. Save the Script
4. Open command prompt and run with `python Group-Administration-Tool-Mass-Kick.py`
5. Enter your username, and password for vrchat
6. If needed enter the 2fa code
7. The application will now start kicking people, you can adjust the time interval under the scripts config if you get rate limited

Written by Dez aka Husband
