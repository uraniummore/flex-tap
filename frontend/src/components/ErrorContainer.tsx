"use client"

import { useContext } from "react"
import { ErrorContext } from "./context/ErrorProvider"

const ErrorContainer = () => {
    const { errors, clearErrors } = useContext(ErrorContext)

    return (
        <div hidden={errors.length === 0} className="relative flex flex-col">
            <div className="absolute flex h-screen w-fit flex-col p-4">
                <div className="z-10 flex flex-col items-center rounded-md bg-[#afa4a4] p-4">
                    {errors.length > 0 &&
                        errors.map((error, index) => (
                            <div key={index} className="mb-4 w-[400px] rounded-md">
                                <h1 className="rounded-t-sm bg-[#d58484] px-2 py-1 text-xl font-bold">
                                    {error.title}
                                </h1>
                                {error.details && (
                                    <p className="rounded-b-sm bg-[#ffd1d1] px-3 py-1.5">
                                        {error.details}
                                    </p>
                                )}
                            </div>
                        ))}
                    <button
                        onClick={clearErrors}
                        className="rounded-sm bg-[#d58484] px-2 py-1 hover:bg-[#d58484]/80"
                    >
                        Hide
                    </button>
                </div>
            </div>
        </div>
    )
}

export default ErrorContainer
