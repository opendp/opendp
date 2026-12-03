use opendp_hax_poc::measurements::randomized_response::make_randomized_response_bool;

#[test]
fn invoke_matches_verified_distribution() {
    let m = make_randomized_response_bool();
    for arg in [false, true] {
        let truthful = (0..=u8::MAX).filter(|&t| m.invoke(&arg, t) == arg).count();
        assert_eq!(truthful, 192); // 3/4 of 256 tapes
    }
}

#[test]
fn map_matches_verified_map() {
    let m = make_randomized_response_bool();
    assert_eq!(m.map(&0), 0);
    assert_eq!(m.map(&1), 2);
    assert_eq!(m.map(&u32::MAX), 2);
}
