import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";
import { homeForTipo, isRouteAllowed } from "@/lib/auth-routes";

const PUBLIC_ROUTES = ["/", "/login"];

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const accessToken = request.cookies.get("access_token")?.value;
  const userTipo = request.cookies.get("user_tipo")?.value;
  const isPublicRoute = PUBLIC_ROUTES.includes(pathname);

  if (accessToken && isPublicRoute) {
    return NextResponse.redirect(new URL(homeForTipo(userTipo), request.url));
  }

  if (!accessToken && !isPublicRoute) {
    return NextResponse.redirect(new URL("/login", request.url));
  }

  if (accessToken && !isPublicRoute && !isRouteAllowed(pathname, userTipo)) {
    return NextResponse.redirect(new URL(homeForTipo(userTipo), request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico|api).*)"],
};
