import { NextResponse } from "next/server"

import { ApiError } from "@/src/lib/api"

export const withErrorHandling =
    <TArgs extends unknown[]>(handler: (...args: TArgs) => Promise<unknown>) =>
    async (...args: TArgs) => {
        try {
            const data = await handler(...args)
            return NextResponse.json(data)
        } catch (error: unknown) {
            if (error instanceof ApiError) {
                return NextResponse.json(
                    {
                        error: error.message,
                        details: error.details,
                    },
                    { status: error.status },
                )
            }

            return NextResponse.json({ error: "Internal server error" }, { status: 500 })
        }
    }
