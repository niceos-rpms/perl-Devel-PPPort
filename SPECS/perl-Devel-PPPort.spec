%global base_version 3.68

# RU: Опциональные тесты (pod).
# EN: Optional tests (pod).
%bcond_without perl_Devel_PPPort_enables_optional_test

Name:           perl-Devel-PPPort
Version:        3.73
Release:        1%{?dist}
Summary:        Perl API portability header generator
Summary(ru):    Генератор заголовка переносимости Perl API

License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/Devel-PPPort
Source0:        https://cpan.metacpan.org/authors/id/A/AT/ATOOMIC/Devel-PPPort-%{base_version}.tar.gz

Patch0:         https://src.fedoraproject.org/rpms/perl-Devel-PPPort/raw/rawhide/f/Devel-PPPort-3.68-Upgrade-to-3.71.patch
Patch1:         https://src.fedoraproject.org/rpms/perl-Devel-PPPort/raw/rawhide/f/Devel-PPPort-3.68-Add-shebang-to-tests.patch
Patch2:         https://src.fedoraproject.org/rpms/perl-Devel-PPPort/raw/rawhide/f/Devel-PPPort-3.71-Upgrade-to-3.72.patch
Patch3:         https://src.fedoraproject.org/rpms/perl-Devel-PPPort/raw/rawhide/f/Devel-PPPort-3.72-Upgrade-to-3.73.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  coreutils
BuildRequires:  findutils
BuildRequires:  gcc
BuildRequires:  make

BuildRequires:  perl
BuildRequires:  perl-devel
BuildRequires:  perl(Config)
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76

BuildRequires:  perl(DynaLoader)
BuildRequires:  perl(File::Path)
BuildRequires:  perl(FindBin)
BuildRequires:  perl(less)
BuildRequires:  perl(lib)
BuildRequires:  perl(Tie::Hash)
BuildRequires:  perl(utf8)
BuildRequires:  perl(warnings)

%if %{with perl_Devel_PPPort_enables_optional_test}
BuildRequires:  perl(Test::Pod) >= 0.95
%endif

# RU: Фильтруем модули, которые лежат внутри parts/ для тестов.
# EN: Filter modules that live under parts/ used only for tests.
%global __requires_exclude %{?__requires_exclude:%__requires_exclude|}perl\\(.::parts/.*\\)

%description
Perl's API has changed over time, gaining new features and functions. The header
file written by this module (typically ppport.h) helps bring newer Perl API
features to older Perl versions.

%description -l ru
Perl API со временем менялся, появлялись новые возможности и функции. Заголовок,
создаваемый этим модулем (обычно ppport.h), помогает использовать более новые
элементы Perl API на старых версиях Perl.

%package        tests
Summary:        Tests for %{name}
Summary(ru):    Тесты для %{name}
Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl(File::Spec)
Requires:       perl(less)
Requires:       perl(Test::Harness)
Requires:       perl(utf8)

%description -n %{name}-tests
Tests from %{name}. Execute them with "%{_libexecdir}/%{name}/test".

%description -l ru -n %{name}-tests
Тесты из %{name}. Запуск: "%{_libexecdir}/%{name}/test".

%{?perl_default_filter}

%prep
%autosetup -p1 -n Devel-PPPort-%{base_version}

# RU: Помогаем генераторам распознать Perl-скрипты.
# EN: Help generators recognize Perl scripts.
for F in t/*.pl parts/*.pl; do
    %{__perl} -i -MConfig -ple 'print $Config{startperl} if $. == 1 && !s{\A#!.*perl\b}{$Config{startperl}}' "$F"
    chmod +x "$F"
done

%build
PERL_MM_USE_DEFAULT=1 \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    OPTIMIZE="%{optflags}" \
    NO_PACKLIST=1 \
    NO_PERLLOCAL=1

%make_build

%install
%make_install

%perl_process_packlist
%perl_gen_filelist

# RU: Устанавливаем тесты отдельно.
# EN: Install tests separately.
install -d %{buildroot}%{_libexecdir}/%{name}
cp -a t parts %{buildroot}%{_libexecdir}/%{name}

chmod +x %{buildroot}%{_libexecdir}/%{name}/t/*.t
%{__perl} -i -pe 's{(ppptmp)}{/tmp/$1}' %{buildroot}%{_libexecdir}/%{name}/t/ppphtest.t
rm -f %{buildroot}%{_libexecdir}/%{name}/t/podtest.t

cat > %{buildroot}%{_libexecdir}/%{name}/test <<'EOF'
#!/bin/sh
cd %{_libexecdir}/%{name} && exec prove -I . -j "$(getconf _NPROCESSORS_ONLN)"
EOF
chmod +x %{buildroot}%{_libexecdir}/%{name}/test

%{_fixperms} -c %{buildroot}

%check
unset PERL_CORE SKIP_SLOW_TESTS
make regen_tests
make test

%files -f %{name}.files
%doc Changes HACKERS README soak TODO

%files tests
%{_libexecdir}/%{name}

%changelog
* Tue Jan 20 2026 NiceOS Team <niceos@ncsgp.ru> - 3.73-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
