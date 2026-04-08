import { API_URL } from "@/src/settings"
import { NextResponse } from "next/server"

export const POST = async (request: Request) => {
    const body = await request.json()

    const response = await fetch(`${API_URL}/exercises`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(body),
    })

    const data = await response.json()
    return NextResponse.json(data)
}

export const DELETE = async (
    _: Request,
    { params }: { params: { exerciseId: string } },
) => {
    const { exerciseId } = await params
    await fetch(`${API_URL}/exercises/${exerciseId}`, {
        method: "DELETE",
    })
}
