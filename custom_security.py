import os
import jwt
from flask import request, redirect, g, flash
from flask_login import login_user
from superset.security import SupersetSecurityManager
import logging

log = logging.getLogger(__name__)

JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'fallback_secret_key')
JWT_ALGORITHMS = ['HS256']

class CustomSecurityManager(SupersetSecurityManager):

    @property
    def authdbview(self):
        from flask_appbuilder.security.views import AuthDBView
        from flask_appbuilder import expose

        class CustomAuthDBView(AuthDBView):
            
            @expose('/login/', methods=['GET', 'POST'])
            def login(self):
                token = None
                auth_header = request.headers.get('Authorization')
                if auth_header and auth_header.startswith('Bearer '):
                    token = auth_header.split(' ')[1]

                if not token:
                    log.debug("No JWT token found, falling back to standard login.")
                    return super().login()

                try:
                    payload = jwt.decode(
                        token,
                        JWT_SECRET_KEY,
                        algorithms=JWT_ALGORITHMS
                    )
                    
                    if g.user is not None and g.user.is_authenticated:
                        return redirect(self.appbuilder.get_url_for_index)

                    user = self.appbuilder.sm.auth_user_jwt(payload)

                    if user:
                        login_user(user, remember=False)
                        return redirect(self.appbuilder.get_url_for_index)
                    else:
                        log.warning(f"User from JWT not authorized or provisioning failed.")
                        flash('Login failed: You are not authorized to access this application.', 'danger')
                        return redirect('/login/')

                except jwt.ExpiredSignatureError:
                    log.warning("JWT token has expired.")
                    flash('Your token has expired. Please log in again.', 'warning')
                    return super().login()
                except jwt.InvalidTokenError as e:
                    log.error(f"Invalid JWT token: {e}")
                    flash('Invalid token. Please log in again.', 'danger')
                    return super().login()
                except Exception as e:
                    log.error(f"Error during JWT authentication: {e}")
                    flash('An unexpected error occurred during login.', 'danger')
                    return super().login()
        
        return CustomAuthDBView

    def auth_user_jwt(self, payload):
        
        username = payload.get('sub')
        email = payload.get('email')
        first_name = payload.get('first_name')
        last_name = payload.get('last_name')
        external_roles = payload.get('roles', [])

        if not all([username, email, first_name, last_name]):
            log.error(
                f"Invalid JWT payload. Missing one or more required claims: "
                f"sub, email, first_name, last_name."
            )
            return None

        superset_roles = self.map_roles(external_roles)

        if not superset_roles:
            log.warning(
                f"User {username} with roles {external_roles} denied access. "
                f"No valid Superset role mapping."
            )
            return None

        user = self.find_user(username=username)

        if not user:
            log.info(f"User {username} not found. Auto-provisioning...")
            user = self.add_user(
                username=username,
                first_name=first_name,
                last_name=last_name,
                email=email,
                role=superset_roles
            )
            if not user:
                log.error(f"Failed to create new user {username} in Superset DB.")
                return None
            log.info(f"Successfully created user: {username}")
        
        else:
            log.debug(f"User {username} found. Syncing details.")
            user.first_name = first_name
            user.last_name = last_name
            user.email = email
            user.roles = superset_roles
            self.update_user(user)

        return user


    def map_roles(self, external_roles):
        superset_role_objects = []
        
        if 'admin' in external_roles or 'coadmin' in external_roles:
            superset_admin_role = self.find_role('Admin')
            
            if superset_admin_role:
                superset_role_objects.append(superset_admin_role)
                log.info(f"Mapping external roles {external_roles} to Superset 'Admin'.")
            else:
                log.error("Could not find the 'Admin' role in Superset to map to.")

        return superset_role_objects