import { API_URL } from "@/src/settings"

export class ApiError extends Error {
    status: number
    details: unknown

    constructor(message: string, status: number, details: unknown = null) {
        super(message)
        this.name = "ApiError"
        this.status = status
        this.details = details
    }
}

export const apiFetch = async <T>(
    path: string,
    init?: RequestInit,
): Promise<T> => {
    const response = await fetch(`${API_URL}${path}`, init)

    let payload: unknown = null
    if (response.status !== 204) {
        const contentType = response.headers.get("content-type") ?? ""
        if (contentType.includes("application/json")) {
            payload = await response.json()
        } else {
            const textPayload = await response.text()
            payload = textPayload.length > 0 ? textPayload : null
        }
    }

    if (!response.ok) {
        throw new ApiError("Upstream API request failed", response.status, payload)
    }

    return payload as T
}
