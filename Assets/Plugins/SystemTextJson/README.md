System.Text.Json 8.0.5 for .NET Standard 2.0, with System.Text.Encodings.Web 8.0.0, Microsoft.Bcl.AsyncInterfaces 8.0.0 and
System.Runtime.CompilerServices.Unsafe 6.0.0, from NuGet. The game reads its JSON with it; Unity has no copy of its own.
MIT licence (.NET Foundation): https://github.com/dotnet/runtime/blob/main/LICENSE.TXT
If Unity reports a duplicate System.Runtime.CompilerServices.Unsafe (a package that ships one), delete this folder's copy.
