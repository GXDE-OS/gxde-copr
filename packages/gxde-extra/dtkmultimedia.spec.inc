
%package -n dtkocr
Summary:        DTK6 OCR inference library

%description -n dtkocr
DTK6 optical character recognition library and inference data.

%package -n dtkocr-devel
Summary:        Development files for dtkocr
Requires:       dtkocr%{?_isa} = %{version}-%{release}

%description -n dtkocr-devel
Headers and build metadata for the DTK6 OCR library.

%package -n dtktablerecognizer
Summary:        DTK6 table structure recognition library

%description -n dtktablerecognizer
DTK6 document table structure recognition library and inference data.

%package -n dtktablerecognizer-devel
Summary:        Development files for dtktablerecognizer
Requires:       dtktablerecognizer%{?_isa} = %{version}-%{release}
Requires:       dtkocr-devel%{?_isa} = %{version}-%{release}

%description -n dtktablerecognizer-devel
Headers and build metadata for the DTK6 table structure recognition library.

%files -n dtkocr -f dtkocr-runtime.files
%license upstream/LICENSES/

%files -n dtkocr-devel -f dtkocr-devel.files

%files -n dtktablerecognizer -f dtktablerecognizer-runtime.files
%license upstream/LICENSES/

%files -n dtktablerecognizer-devel -f dtktablerecognizer-devel.files
