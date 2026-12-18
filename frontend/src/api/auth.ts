import { request } from "./client";
import type { Token, User } from "./types";

export function registerUser(data: {
  email: string;
  password: string;
  full_name: string;
}): Promise<User> {
  return request<User>("/auth/register", {
    method: "POST",
    json: data,
    auth: false,
  });
}

export function loginUser(email: string, password: string): Promise<Token> {
  // The API uses OAuth2 form login: form fields named "username" and "password".
  return request<Token>("/auth/login", {
    method: "POST",
    form: { username: email, password },
    auth: false,
  });
}

export function fetchMe(): Promise<User> {
  return request<User>("/users/me");
}