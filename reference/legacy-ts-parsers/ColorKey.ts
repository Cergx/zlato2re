export const isNativeColorKey = (red: number, green: number, blue: number): boolean =>
    red === 255 && green === 0 && blue === 255;

export const isNativeColorKeyWord = (red: number, green: number, blue: number, storedAlpha: number): boolean =>
    isNativeColorKey(red, green, blue) && storedAlpha === 0;
