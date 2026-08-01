#!/usr/bin/env python3
"""
VRChat group member remover (kick) helper.
Supports email OTP + authenticator 2FA.
Use only on groups you own. Add delays. Use at your own risk.
"""

import time
import getpass
from vrchatapi import Configuration, ApiClient
from vrchatapi.api import authentication_api, groups_api
from vrchatapi.exceptions import UnauthorizedException, ApiException
from vrchatapi.models.two_factor_auth_code import TwoFactorAuthCode
from vrchatapi.models.two_factor_email_code import TwoFactorEmailCode

# ============ CONFIG ============
GROUP_ID = "GROUP ID HERE"  # your group ID
DELAY_SECONDS = 1.5
DRY_RUN = True
USER_AGENT = "GroupCleanup/1.0 hello@vrchat.com"  # REQUIRED
# ================================

def main():
    username = input("VRChat username: ").strip()
    password = getpass.getpass("VRChat password: ")

    config = Configuration(
        username=username,
        password=password,
    )

    with ApiClient(config) as api_client:
        api_client.user_agent = USER_AGENT

        auth_api = authentication_api.AuthenticationApi(api_client)

        try:
            current_user = auth_api.get_current_user()
        except UnauthorizedException as e:
            # VRChat returns status 200 when 2FA is required
            if e.status == 200:
                if "Email 2 Factor Authentication" in e.reason:
                    code = input("Email 2FA Code: ").strip()
                    auth_api.verify2_fa_email_code(
                        two_factor_email_code=TwoFactorEmailCode(code)
                    )
                elif "2 Factor Authentication" in e.reason:
                    code = input("2FA Code (from authenticator app): ").strip()
                    auth_api.verify2_fa(
                        two_factor_auth_code=TwoFactorAuthCode(code)
                    )
                else:
                    print("Login failed:", e)
                    return

                # Finish login after verifying the code
                current_user = auth_api.get_current_user()
            else:
                print("Login failed:", e)
                return
        except ApiException as e:
            print("API error during login:", e)
            return

        print(f"Logged in as: {current_user.display_name} ({current_user.id})")

        groups = groups_api.GroupsApi(api_client)

        offset = 0
        page_size = 100
        total_kicked = 0

        while True:
            try:
                members = groups.get_group_members(
                    group_id=GROUP_ID,
                    n=page_size,
                    offset=offset
                )
            except ApiException as e:
                print("Failed to list members:", e)
                break

            if not members:
                break

            for member in members:
                user_id = member.user_id
                display = member.user.display_name if member.user else user_id

                if user_id == current_user.id:
                    continue

                print(f"{'[DRY-RUN] Would kick' if DRY_RUN else 'Kicking'}: {display} ({user_id})")

                if not DRY_RUN:
                    try:
                        groups.kick_group_member(group_id=GROUP_ID, user_id=user_id)
                        total_kicked += 1
                        time.sleep(DELAY_SECONDS)
                    except ApiException as e:
                        print(f"  Failed: {e}")
                        time.sleep(DELAY_SECONDS * 2)

            if len(members) < page_size:
                break
            offset += page_size
            time.sleep(0.5)

        print(f"\nDone. Members processed/kicked: {total_kicked}")
        if DRY_RUN:
            print("This was a dry run. Set DRY_RUN = False to actually remove members.")

if __name__ == "__main__":
    main()